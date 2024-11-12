from abc import abstractmethod

import pymel.core as pm
from maya import cmds
from pymel.core import Attribute
from pymel.core.nodetypes import Transform

from smks_core.logging import LOGGER
from smks_core.python.maths_constants import AXES, AXES_VEC
from smks_core.maya.rigging.enums import RigModes
from smks_core.maya.rigging.reset_attributes import store_reset_attr_data
from smks_core.maya.nodes.enums import MayaNodeType

from smks_core.python.math_tools import (compare_list_values,
                                         similar_float_lists)

from smks_core.maya.display import (get_color_targets,
                                    copy_color_settings)
from smks_core.maya.nodes.shapes.enums import MayaShape
from smks_core.maya.nodes.xforms.constants import MAYA_IDENTITY

from smks_core.maya.nodes.xforms.pymel import (create_base_joint,
                                               create_fk_joint,
                                               create_ik_joint, set_limits)
from smks_core.maya.rigging.curve_tools import copy_curve_shape
from smks_core.maya.rigging.display import (set_auto_color, MAYA_RGB_COLORS,
                                            AnimTypes)

from smks_core.pymonk.assets.maya.builders.rig_builders._abstract_rig_builder import (
    _AbstractRigBuilder)
from smks_core.pymonk.exceptions import (ExistingTipJointError,
                                         MissingLimbModelAttributeError)
from smks_core.pymonk.assets.maya.limbs.models.limb_model_properties import item_root_limb_property, item_limb_property
from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import (
    AttributeRegistry as Ae)


class _BaseRigBuilder(_AbstractRigBuilder):

    @staticmethod
    def _add_target_to_blend_matrix_node(blend):
        """
        Add a new target entry to the blendMatrix node to allow connection.
        Achieves the same result as clicking on the 'Add New Item' button from
        the Maya Attribute Editor.
        :param blend: pm.nt.BlendMatrix
        :return: new added index
        """
        # Get the existing array indices to figure out what the next index is:
        existing_indices = blend.target.get(mi=True)
        if existing_indices:
            next_idx = max(existing_indices) + 1
        else:
            next_idx = 0

        # Read an attribute on the element to cause it to be created.
        blend.target[next_idx].targetMatrix.get()
        return next_idx

    @staticmethod
    def _disconnect_inverse_scale(joint):
        """
        Disconnecting whatever is connected to
        Args:
            joint (pm.nt.Joint): joint node

        Returns:
            None
        """
        joint.inverseScale.disconnect()
        # inv_s_attr = joint.inverseScale
        # LOGGER.info(f'disconnecting whatever is connected to: {inv_s_attr}')
        # inc_connections = pm.listConnections(inv_s_attr, p=True, s=True,
        #                                      d=False)
        # if inc_connections:
        #     assert len(inc_connections) == 1, ('Expected a single input '
        #                                        f'connection from {inv_s_attr} '
        #                                        f'got: {inc_connections}.')
        #     LOGGER.info(f'    disconnecting {inc_connections[0]} from'
        #                 f' {inv_s_attr}...')
        #     pm.disconnectAttr(inc_connections[0], inv_s_attr)

    @staticmethod
    def _is_null(item):
        """

        Args:
            item:

        Returns:

        """
        assert isinstance(item, pm.nt.Transform)
        item_shapes = item.getShapes()
        assert not item_shapes, (f'Expected a shapeless null, got: {item}, '
                                 f'with shapes: {item_shapes}.')

    @staticmethod
    def _get_extra_part(name_suffix, i):
        """

        Args:
            name_suffix:
            i (int):

        Returns:

        """
        if i == -1:
            return f'total_{name_suffix}'
        else:
            return f'{name_suffix}{i}'

    @classmethod
    def _disconnect_inverse_scales(cls, joints):
        for joint in joints:
            cls._disconnect_inverse_scale(joint)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._DELETE_ATTRIBUTES.update({Ae.BLEND_SKIN_JOINTS, Ae.IK_JOINTS,
                                        Ae.IK_ANIMS})
        self._fk_attr = None
        self._switch_anim = None

    global_scale_null = item_root_limb_property(Ae.GLOBAL_SCALE_NULL, None)
    skin_global_scale_null = item_limb_property(Ae.SKIN_GLOBAL_SCALE_NULL, None)
    tip_joint = item_limb_property(Ae.TIP_JOINT, None)
    fk_anim_grp = item_limb_property(Ae.FK_ANIM_GRP, None)
    children_anims_anchor = item_limb_property(Ae.CHILDREN_ANIMS_ANCHOR, None)

    @property
    def switch_anim(self):
        if self._switch_anim is None:
            self._switch_anim = self.get_switch_anim_recursive()
        _switch_anim = self._switch_anim
        if _switch_anim:
            return _switch_anim
        return self.get_element(Ae.SWITCH_ANIM)

    @property
    def limb_geometries(self):
        return self.get_elements(Ae.LIMB_GEOMETRIES)

    @property
    def bend_anim_nulls(self):
        return self.get_elements(Ae.BEND_ANIM_NULLS)

    @property
    def bend_extreme_anim_nulls(self):
        return self.get_elements(Ae.BEND_EXTREME_ANIM_NULLS)

    @property
    def leader_anim_nulls(self):
        # return self.get_elements(Ae.LEADER_ANIM_NULLS)
        bend_anim_nulls = self.bend_anim_nulls
        leader_anim_nulls = list(bend_anim_nulls)
        bend_extreme_anim_nulls = self.bend_extreme_anim_nulls
        extreme_amount = len(bend_extreme_anim_nulls)
        assert extreme_amount == 2, (f'Expected 2 extreme bend anim nulls, '
                                     f'got {extreme_amount}: '
                                     f'{bend_extreme_anim_nulls}.')
        leader_anim_nulls.insert(0, bend_extreme_anim_nulls[0])
        leader_anim_nulls.append(bend_extreme_anim_nulls[-1])
        return leader_anim_nulls

    @property
    def ik_color(self):
        # return PymonkEnum.SIDE_TO_COLOR_IK.get(self.side)
        return MAYA_RGB_COLORS[AnimTypes.IK][self.side]

    @property
    def switch_color(self):
        return MAYA_RGB_COLORS[AnimTypes.SWITCH][self.side]

    @property
    def base_skin_joint(self):
        return self.skin_joints[0]

    @property
    def fk_joints(self):
        return self.get_elements(Ae.FK_JOINTS)

    @property
    def fk_anim_nulls(self):
        return self.get_elements(Ae.FK_ANIM_NULLS)

    @property
    def display_anim(self):
        return self.root.fk_anims[0]

    @property
    def global_scale_attr(self):
        return self.global_scale_null.sy

    @property
    def blend_skin_joints(self):
        return self.get_elements(Ae.BLEND_SKIN_JOINTS)

    @property
    def blend_skin_joint_attrs(self):
        return [pm.PyNode(f'{_}.{Ae.ORIENT_BLEND}')
                for _ in self.blend_skin_joints]

    @property
    def mass_comp_amount_attr(self):
        return self.get_attribute(Ae.MASS_COMP_AMOUNT)

    @property
    def stretch_amount_attr(self):
        return self.get_attribute(Ae.STRETCH_AMOUNT)

    @property
    def guide_joint(self):
        return self.guide_joints[0]

    @property
    def rig_mode(self):
        try:
            return self.get_attribute_value(Ae.RIG_MODE)
        except MissingLimbModelAttributeError as e:
            return RigModes.DEFAULT

    @property
    def is_attached_to_skeleton(self):
        """
        Returns (bool):
            True if parent limb's rig mode is set to Parent Constraint,
            False otherwise.
        """
        return self.parent.rig_mode == RigModes.PARENT_CONSTRAINT

    @property
    def rig_mode_is_connection(self):
        return self.rig_mode == RigModes.CONNECTION

    @property
    def rig_mode_is_constraint(self):
        return self.rig_mode == RigModes.PARENT_CONSTRAINT

    @property
    def fk_chain_connected_anim_nulls(self):
        return self.get_elements(Ae.FK_CHAIN_CONNECTED_ANIM_NULLS)

    def get_switch_anim_recursive(self, return_limb=False):
        """
        Return item connected into given pymel_limbs's switch_anim, or
        recursively returns parent limbs' switch_anim.

        :param return_limb: set to True if you want to return the first
        pymel_limbs with a switch_anim instead of the switch_anim itself.
        :type return_limb: bool
        :return: switch anim controller
        :rtype: pm.nt.Transform
        """
        switch_anim = self.get_element(Ae.SWITCH_ANIM)
        if self.is_root:
            assert not switch_anim
            return None
        if switch_anim:
            return self if return_limb else switch_anim
        return self.parent.get_switch_anim_recursive(return_limb=return_limb)

    def _create_groups(self):
        """
        Create self.ik_anim_grp and self.system_grp.
        """
        pass

    def _pre_build(self):
        """
        Write a message about running current Builder.
        """
        LOGGER.info(f'Running {self}...')

    def _create_fk_joint(self, name, parent=None, matrix=MAYA_IDENTITY, radius=1.0,
                         pymonk_type=Ae.FK_JOINTS):
        """
        Create a joint named after label and side
        :param name: extra string to be added to the name after side and
        limb_name
        :type name: str
        :param parent: optional transform parent (optional)
        :type parent: pm.Transform
        :param matrix: optional matrix so the item is created with a
        specific
        transformation
        :type matrix: list, tuple
        :param pymonk_type: type of PymelLimb element to be connected
        to. Default is Ae.SKIN_JOINTS (optional)
        :type pymonk_type: str
        :return: joint node
        :rtype: pm.nt.Joint
        """
        joint = create_fk_joint(matrix=matrix, extra_part=name, parent=parent,
                                radius=radius, **self.naming_args)
        self.connect_multi_element(joint, pymonk_type)
        return joint

    def get_ancestor_of_type(self, limb_type, recursive=False):
        """
        Retrieve the first parent of the current limb with a specific type.

        Parameters:
        - limb_type (str): The type of limb to search for in the parent
                           hierarchy.
        - recursive (bool, optional): If True, recursively search through
                                      ancestors. Defaults to False.

        Returns:
        - Limb or None: The first parent with the specified limb type, or None
                        if not found.

        Note:
        If the current limb is the root, the method returns None since the root
        has no parent.

        Example:
        ```
        # Assuming limb is an instance of Limb class
        parent_arm = limb.get_parent_of_type("arm")
        ```

        """
        if self.is_root:
            return None

        parent = self.parent
        if parent.type == limb_type:
            return parent

        if recursive:
            return parent.get_ancestor_of_type(limb_type, recursive=recursive)
        return None

    def get_child_of_type(self, limb_type):
        children = self.children
        if not children:
            LOGGER.info('No children, returning None')
            return None
        elif len(children) == 1:
            only_child = children[0]
            LOGGER.info(f'returning only_child: {only_child}')
            return only_child
        else:
            for child in children:
                LOGGER.info(f'child: {child}')
                child_type = child.type
                LOGGER.info(f'child_type: {child_type}')
                if child_type == limb_type:
                    LOGGER.info(f'child_type {child_type} == limb_type '
                                f'{limb_type}.')
                    LOGGER.info(f'returning child: {child}')
                    return child
            LOGGER.info('No matching child among children, returning None.')
            return None



    def _create_ik_joint(self, name, parent=None, matrix=MAYA_IDENTITY, radius=1.0,
                         pymonk_type=Ae.IK_JOINTS):
        """
        Create a joint named after label and side
        :param name: extra string to be added to the name after side and
        limb_name
        :type name: str
        :param parent: optional transform parent (optional)
        :type parent: pm.Transform
        :param matrix: optional matrix so the item is created with a
        specific
        transformation
        :type matrix: list, tuple
        :param pymonk_type: type of PymelLimb element to be connected
        to. Default is Ae.SKIN_JOINTS (optional)
        :type pymonk_type: str
        :return: joint node
        :rtype: pm.nt.Joint
        """
        LOGGER.debug('Creating ik joint...')
        LOGGER.debug(f'radius: {radius}')
        joint = create_ik_joint(matrix=matrix, extra_part=name, parent=parent,
                                radius=radius, **self.naming_args)

        self._initialize_joint_from_maya_limb_model(joint)

        self.connect_multi_element(joint, pymonk_type)
        return joint

    def _create_base_joint(self, name, parent=None, matrix=MAYA_IDENTITY, radius=1.0,
                           pymonk_type=Ae.SYSTEM_NODES):
        """
        Create a joint named after label and side
        :param name: extra string to be added to the name after side and
        limb_name
        :type name: str
        :param parent: optional transform parent (optional)
        :type parent: pm.Transform
        :param matrix: optional matrix so the item is created with a
        specific
        transformation
        :type matrix: list, tuple
        :param pymonk_type: type of PymelLimb element to be connected
        to. Default is Ae.SKIN_JOINTS (optional)
        :type pymonk_type: str
        :return: joint node
        :rtype: pm.nt.Joint
        """
        joint = create_base_joint(matrix=matrix, extra_part=name, parent=parent,
                                  radius=radius, **self.naming_args)
        self._initialize_joint_from_maya_limb_model(joint)
        self.connect_multi_element(joint, pymonk_type)
        return joint

    def _create_tip_joint(self):
        """
        Create a base tip joint based on tip_guide's position.
        """
        if self.tip_joint:
            raise ExistingTipJointError(f'A Tip joint already exists for {self}'
                                        f'.')

        LOGGER.debug(f'Creating tip_joint for limb {self}...')
        source_joints = self.skin_joints
        parent = source_joints[-1]
        matrix = pm.xform(self.tip_guide, q=True, ws=True, matrix=True)
        radius = parent.radius.get()
        kwargs = {'name': 'tip', 'parent': parent, 'radius': radius, 'matrix':
                  matrix}
        self.tip_joint = self._create_base_joint(**kwargs)
        tip_joint = self.tip_joint
        pm.makeIdentity(tip_joint, t=False, r=True, s=True, apply=True)
        tip_joint.jo.set(0, 0, 0)
        tip_joint.r.set(0, 0, 0)
        LOGGER.debug(f'{self} tip_joint: {self.tip_joint}')

    def _create_ik_anim(self, *args, **kwargs):
        kwargs['pymonk_type'] = Ae.IK_ANIMS
        ik_anim = self._create_anim(*args, **kwargs)
        # set_color(ik_anim, self.ik_color)
        self._set_anim_color(ik_anim, self.ik_color)

        return ik_anim

    def _get_skin_joint_parent(self, name, parent, matrix=MAYA_IDENTITY):
        if parent is None:
            parent = self._get_best_skin_joint_parent()
        if parent == self.global_skin_grp:
            self.skin_global_scale_null = self._create_null(
                f'{name}_skin_global_scale', parent=parent,
                matrix=matrix)
            parent = self.skin_global_scale_null
        return parent

    def _create_skin_joint(self, name, radius=1.0, parent=None,
                           matrix=MAYA_IDENTITY):
        joint = self._create_joint(name, parent=parent, matrix=matrix)
        joint.radius.set(radius)
        pm.makeIdentity(joint, t=False, r=True, s=True, apply=True)
        return joint

    def _create_skin_joints(self):
        """
        Create skin joints for every guide_joint the limbs has
        """
        parent = None
        for i, guide_jnt in enumerate(self.guide_joints):
            kwargs = {'matrix': pm.xform(guide_jnt, q=True, ws=True, m=True)}
            name = str(i + 1)
            radius = guide_jnt.radius.get()
            kwargs['parent'] = self._get_skin_joint_parent(name, parent,
                                                           **kwargs)
            parent = self._create_skin_joint(name=name, radius=radius, **kwargs)

    def _blend_orients(self, item_a, item_b, item_c, i):
        """
        Get a mixed orientation of item_a and item_b, at item_b's position
        to drive item_c's xform attributes (translations, rotations, scales).
        Example usage: - use it on arm_2_skin to get a blended orient of
        arm_2_skin and arm_1_skin's orient. Can be used to blend elbows bend
        orientation.
        Args:
            item_a (pm.nt.Transform):
            item_b (pm.nt.Transform):
            item_c (pm.nt.Transform):
            i (int):

        Returns (pm.Attribute): blend leader attribute

        """
        dm_a = self._get_decompose_matrix_node(item_a)
        dm_b = self._get_decompose_matrix_node(item_b)

        name_a = item_a.nodeName()
        name_b = item_b.nodeName()
        mixed_name = f'{name_a}_{name_b}'

        mixed_matrix = self._get_mixed_matrix(dm_a, dm_b,
                                              extra_part=f'{i}_{mixed_name}')

        # blend matrices
        bm = self._create_node(MayaNodeType.BLEND_MATRIX,
                               extra_part=f'blend_{i}_{mixed_name}_orient')
        pm.connectAttr(mixed_matrix, bm.inputMatrix)
        added_index = self._add_target_to_blend_matrix_node(bm)
        pm.connectAttr(item_b.worldMatrix, bm.target[added_index].targetMatrix)

        pm.connectAttr(bm.outputMatrix, item_c.offsetParentMatrix)

        blend_leader_attr = self._add_model_attribute(item_c, Ae.ORIENT_BLEND)
        pm.connectAttr(blend_leader_attr, bm.envelope)
        return blend_leader_attr

    def _create_blend_skin_joints(self):
        """
        for each couple of skin_joints and its parent, create a new
        blend_joint placed like the skin_join that holds an attribute to
        switch between the skin_joint's and its parent's orientation.
        :return:
        """
        skin_joints = self.skin_joints
        parent = self._get_best_skin_joint_parent()
        for i, joint in enumerate(skin_joints):
            blend_radius = joint.radius.get() * .95
            blend_joint = self._create_joint(f'{str(i + 1)}_blend',
                                             parent=self.global_skin_grp,
                                             radius=blend_radius,
                                             pymonk_type=Ae.BLEND_SKIN_JOINTS)
            blend_attr = self._blend_orients(parent, joint, blend_joint, i)
            parent = joint

    def _duplicate_guide_jnt_shape(self, guide_jnt, controller):
        source_shapes = guide_jnt.getShapes(type=MayaShape.NURBS_CURVE)
        destination_shapes = controller.getShapes(type=MayaShape.NURBS_CURVE)
        for i, source_shape in enumerate(source_shapes):
            if i >= len(destination_shapes):
                destination_shape = self._create_controller_shape(controller)[0]
            else:
                destination_shape = destination_shapes[i]
            copy_curve_shape(source_shape, destination_shape)
            copy_color_settings(source_shape, destination_shape)
            new_index = destination_shape.overrideColor.get()

    def _create_anims(self):
        """
        Create anim controllers for every guide_joint the limbs has
        """
        first_controller_parent = self._get_first_anim_parent()
        parent = None
        if not self.fk_anim_grp:
            parent = first_controller_parent

        anims = []
        for i, guide_jnt in enumerate(self.guide_joints):
            name = str(i + 1)
            kwargs = {'matrix': pm.xform(guide_jnt, q=True, ws=True,
                                         matrix=True)}
            null = self._create_null(name, parent=parent, **kwargs)
            self.connect_multi_element(
                null, Ae.FK_ANIM_NULLS,
                element_plug_attribute_name=Ae.LIMB_PART_LABEL)
            parent_controller = anims[-1] if i else \
                first_controller_parent
            anim = self._create_anim(name, parent=null,
                                     parent_controller=parent_controller,
                                     **kwargs)
            anims.append(anim)
            self._duplicate_guide_jnt_shape(guide_jnt, anim)

            parent = anim

    def _parent_children_skin_joints(self):
        """
        Automatically parent skin joints from children PymelLimbs in case of
        single limbs rebuild.
        """
        for child in self.children:
            child_skin_joints = child.skin_joints
            if child_skin_joints:
                pm.parent(child_skin_joints[0], self.skin_joints[-1])

    def _parent_children_controllers(self):
        """
        Automatically parent children PymelLimbs fk controllers in.
        """
        for child in self.children:
            try:
                child_fk_controllers = child.fk_anims
                if child_fk_controllers:
                    pm.parent(child_fk_controllers[0],
                              self.best_fk_anim_parent)
            except MissingLimbModelAttributeError:
                continue

    def _store_reset_attr_data(self):
        """
        Store reset attributes data
        :return:
        """
        kwargs = {'naming_convention': self.naming_convention}
        for anim in self.anims:
            store_reset_attr_data(anim, **kwargs)

    def _parent_children_elements(self):
        self._parent_children_skin_joints()
        self._parent_children_controllers()
        self._store_reset_attr_data()

    def _auto_color_controllers(self):
        controllers = self.anims
        if controllers:
            set_auto_color(controllers)

    def _post_build(self):
        """
        Display a success message.
        :return:
        :rtype:
        """
        LOGGER.info(f'Successfully ran {self}.')
        print('')

    @staticmethod
    def _check_orientation(joint):
        orient = pm.xform(joint, q=True, ws=True, ro=True)
        if not all(compare_list_values(orient, (0, 0, 0))):
            message = f'Expected an orient of (0, 0 ,0), got {orient}.'
            LOGGER.warning(message)
            # raise RuntimeError(message)

    @staticmethod
    def _compare_matrices(matrix1, matrix2):
        if not all(compare_list_values(matrix1, matrix2)):
            for i1, i2 in zip(matrix1, matrix2):
                LOGGER.debug(f'{i1} {i2}')
            raise ValueError(f'Some values do not match between {matrix1} and '
                             f'{matrix2}.')

    @staticmethod
    def _check_item_matrix(item, ref_matrix):
        """
        Check that given item's world matrix is equal to ref_matrix.
        :param item: item to check
        :type item: pm.nt.Transform
        :param ref_matrix: tuple or list of 16 values
        :type ref_matrix: list, tuple
        :return: True if items' world matrix is equal to ref_matrix.
        :rtype: bool
        """
        bend_anim_matrix = pm.xform(item, q=True, ws=True, matrix=True)
        if not similar_float_lists(bend_anim_matrix, ref_matrix):
            raise ValueError(f'Expected matrix:\n{ref_matrix}\nfor new '
                             f'bend_anim {item}, got:\n'
                             f'{bend_anim_matrix}')
        return True

    def _get_decompose_matrix_node(self, transform):
        """
        Retrieves or creates a DecomposeMatrix node for the given transform.

        Args:
            transform (PyNode): The transform node for which the
            DecomposeMatrix node is needed.

        Returns:
            nt.DecomposeMatrix: If an existing DecomposeMatrix node is found,
                                it is returned.
                                If not, a new DecomposeMatrix node is created
                                and returned.

        Raises:
            AssertionError: If multiple DecomposeMatrix nodes are found for the
                            given transform.
        """
        node_type = MayaNodeType.DECOMPOSE_MATRIX
        connections = pm.listConnections(transform.worldMatrix, type=node_type,
                                         d=True, s=False)
        if connections:
            assert len(connections) == 1, (f'Expected only one {node_type} '
                                           f'node, got {len(connections)}: '
                                           f'{connections}')
            return connections[0]
        else:
            world_position_dm = self._create_node(
                item_type=node_type,
                extra_part=f'{transform}_ws_pos')
            pm.connectAttr(transform.worldMatrix[0],
                           world_position_dm.inputMatrix)
            return world_position_dm

    def _get_mixed_matrix(self, dm_a, dm_b, extra_part=''):
        # use translate from item b and rotate scale from item a
        cm = self._create_node(MayaNodeType.COMPOSE_MATRIX,
                               extra_part=f'mixed_{extra_part}')
        pm.connectAttr(dm_b.outputTranslate, cm.inputTranslate)
        pm.connectAttr(dm_a.outputRotate, cm.inputRotate)
        pm.connectAttr(dm_a.outputScale, cm.inputScale)
        return cm.outputMatrix

    def _connect_matrix_to_xforms(self, input_matrix, transform, extra_part=''):
        """

        Args:
            input_matrix:
            transform:
            extra_part:

        Returns:

        """
        dm_c = self._create_node(MayaNodeType.DECOMPOSE_MATRIX,
                                 extra_part=extra_part)
        pm.connectAttr(input_matrix, dm_c.inputMatrix)
        pm.connectAttr(dm_c.outputTranslate, transform.translate)
        pm.connectAttr(dm_c.outputRotate, transform.rotate)
        pm.connectAttr(dm_c.outputScale, transform.scale)

    def _get_delta_vector(self, ws_pos_a_attr, ws_pos_b_attr):
        """
        Computes the delta vector between two world space positions.

        Args:
           ws_pos_a_attr (str): Attribute representing the first world space
                                position.
           ws_pos_b_attr (str): Attribute representing the second world space
                                position.

        Returns:
           pm.Attribute: The output attribute of a PlusMinusAverage node
                         representing the delta vector between the two world
                         space positions.
        """
        delta_pma = self._create_node(
            item_type=MayaNodeType.PLUS_MINUS_AVERAGE,
            extra_part=f'{ws_pos_a_attr}_{ws_pos_b_attr}_delta')
        delta_pma.operation.set(2)

        # subtract world space position a vector, from ws position b
        pm.connectAttr(ws_pos_b_attr, delta_pma.input3D[0])
        pm.connectAttr(ws_pos_a_attr, delta_pma.input3D[1])
        return delta_pma.output3D

    def _scale_vector(self, delta_vector, core_name, scalar_factor=0.5,
                      scale_attr=None):
        """
        Blend a delta vector with a given core vector using a Multiply/Divide
        node.

        Args:
            delta_vector (pm.Attribute): The input vector to be blended.
            core_name (str): The core vector's name used for naming conventions.
            scalar_factor (float, optional): The scalar factor for blending.
                                             Defaults to 0.5.
            scale_attr (pm.Attribute, optional): The vector attribute
                                                        for blending.
                                                        Defaults to None.

        Returns:
            str: The name of the output vector attribute from the Multiply/Divide
            node.
        """
        blend_md = self._create_node(item_type=MayaNodeType.MULTIPLY_DIVIDE,
                                     extra_part=f'{core_name}_blend_vector')
        pm.connectAttr(delta_vector, blend_md.input1)
        if scale_attr:
            pm.connectAttr(scale_attr, blend_md.input2X)
            pm.connectAttr(scale_attr, blend_md.input2Y)
            pm.connectAttr(scale_attr, blend_md.input2Z)
        else:
            blend_md.input2.set(*(scalar_factor,) * 3)

        return blend_md.output

    def _get_offset_vector(self, vector_a, vector_b, core_name):
        """
        Calculate the offset vector between two input vectors.

        This function creates a PlusMinusAverage (PMA) node to calculate the
        offset vector between two input vectors (`vector_a` and `vector_b`).
        The result
        represents the difference between the world space positions of the
        vectors.

        Args:
            vector_a (str): The first input vector attribute.
            vector_b (str): The second input vector attribute.

        Returns:
            str: The name of the output 3D vector attribute representing the
            offset vector.

        Example:
            get_offset_vector('transformA.worldPosition',
                              'transformB.worldPosition', 'offsetAB')
            Returns the name of the output 3D vector attribute representing
            the offset between the world positions of transformA and transformB.
        """
        sum_pma = self._create_node(item_type=MayaNodeType.PLUS_MINUS_AVERAGE,
                                    extra_part=f'{core_name}_origin_offset')
        sum_pma.operation.set(1)  # set to sum

        # subtract world space position a vector, from ws position b
        pm.connectAttr(vector_a, sum_pma.input3D[0])
        pm.connectAttr(vector_b, sum_pma.input3D[1])

        return sum_pma.output3D

    def _blend_positions(self, input_xform1, input_xform2, output_xform,
                         lerp_attr, lerp_value=0.5):
        """
        Perform linear interpolation (lerp) between the positions of two
        transforms and connects the resulting position into output_xform's
        position.

        This function allows the interpolation (in the range 0:1) between the
        world positions of two transforms (`input_xform1` & `input_xform2`)
        and drives the output_xform's position based on given lerp
        attr's value.

        Args:
            input_xform1 (PyNode): The first transform node.
            input_xform2 (PyNode): The second transform node.
            output_xform (PyNode): The output transform node.
            lerp_attr (pm.Attribute): linear interpolation attribute.
            lerp_value (float, optional): blend_value

        Returns:
            pm.Attribute: The linear interpolation (lerp) vector.

        Example:
            blend_positions(transform_a, transform_b, transform_c)
            # Returns an attribute representing the blended position of
            transform_a and transform_b.
        """

        LOGGER.info(f'_blend_positions: {input_xform1}, {input_xform2}, '
                    f'{output_xform}')

        # get world_pos_a
        transform_a_dm = self._get_decompose_matrix_node(input_xform1)
        ws_pos_a_attr = transform_a_dm.outputTranslate

        input1_name = input_xform1.nodeName(stripNamespace=True)
        input2_name = input_xform2.nodeName(stripNamespace=True)

        # get world pos b
        transform_b_dm = self._get_decompose_matrix_node(input_xform2)
        ws_pos_b_attr = transform_b_dm.outputTranslate

        delta_vector_attr = self._get_delta_vector(ws_pos_a_attr, ws_pos_b_attr)
        lerp_attr = self._scale_vector(
            delta_vector_attr, core_name=f'{input1_name}_{input2_name}_lerp',
            scalar_factor=lerp_value, scale_attr=lerp_attr)
        output_position_attr = self._get_offset_vector(ws_pos_a_attr, lerp_attr,
                                                       core_name=input1_name)
        pm.connectAttr(output_position_attr, output_xform.t)
        return lerp_attr

    @classmethod
    def _check_color_format(cls, color):
        color_type = type(color)
        assert type(color) in (tuple, list), (f'Expected a color of type '
                                              f'tuple, list, got: {color_type}')
        assert len(color) == 3, ('Expected an rgb color with 3 components, '
                                 f'got: {color}.')

    @classmethod
    def _set_anim_color(cls, item, color):
        cls._check_color_format(color)

        color_targets = get_color_targets(item)
        for target in color_targets:
            target.overrideEnabled.set(1)
            target.overrideRGBColors.set(True)
            target.overrideColorRGB.set(color)

    def _get_add_double_attr(self, attr_1, attr_2, extra_part=''):
        add = self._create_node(MayaNodeType.ADD_DOUBLE_LINEAR,
                                extra_part=extra_part)
        for input_obj, mdl_input in ((attr_1, add.input1),
                                     (attr_2, add.input2)):
            if isinstance(input_obj, pm.Attribute):
                pm.connectAttr(input_obj, mdl_input)
            else:
                mdl_input.set(input_obj)
        return add.output

    def _get_mult_double_attr(self, attr_1, attr_2, extra_part=''):
        """
        Create a multDoubleLinear node to get the result of a multiplication
        between given attributes attr_1 and attr_2 and return the output attr.
        Args:
            attr_1 (pm.nt.Attribute):
            attr_2 (pm.nt.Attribute):
            extra_part (str):

        Returns:
            (pm.nt.Attribute): multiplication result attribute
        """
        mdl = self._create_node(MayaNodeType.MULT_DOUBLE_LINEAR,
                                extra_part=extra_part)
        for input_obj, mdl_input in ((attr_1, mdl.input1),
                                     (attr_2, mdl.input2)):
            if isinstance(input_obj, pm.Attribute):
                pm.connectAttr(input_obj, mdl_input)
            else:
                mdl_input.set(input_obj)
        return mdl.output

    def _get_mult_double3_attr(self, attr_1, attr_2, extra_part='', node=False):
        """
        Create a multiplyDivide node to get the result of a multiplication
        between given attributes attr_1 and attr_2 and return the output attr.
        Args:
            attr_1 (pm.nt.Attribute):
            attr_2 (pm.nt.Attribute):
            extra_part (str):

        Returns:
            (pm.nt.Attribute): multiplication result attribute
        """
        md = self._create_node(MayaNodeType.MULTIPLY_DIVIDE, extra_part=extra_part)
        for input_obj, md_input in ((attr_1, md.input1),
                                     (attr_2, md.input2)):
            if isinstance(input_obj, pm.Attribute):
                pm.connectAttr(input_obj, md_input)
            else:
                md_input.set(input_obj)
        if node:
            return md
        return md.output

    def _get_blended_double_attr(self, attr_1=None, attr_2=None, blender=None,
                                 extra_part=''):
        """
        Create a multDoubleLinear node to get the result of a multiplication
        between given attributes attr_1 and attr_2 and return the output attr.
        Args:
            attr_1 (pm.nt.Attribute):
            attr_2 (pm.nt.Attribute):
            extra_part (str):

        Returns:
            (pm.nt.Attribute): multiplication result attribute
        """
        blend_colors = self._create_node(MayaNodeType.BLEND_COLORS,
                                         extra_part=extra_part)
        for src, dest in ((attr_1, blend_colors.color1R),
                          (attr_2, blend_colors.color2R),
                          (blender, blend_colors.blender)):
            if src:
                if isinstance(src, pm.Attribute):
                    pm.connectAttr(src, dest)
                else:
                    dest.set(src)
        return blend_colors.outputR

    def _get_blended_double3_attr(self, item_a, item_b, attr, blender=0,
                                  extra_part=''):
        """

        Args:
            item_a (pm.nt.Transform, pm.nt.Joint):
            item_b (pm.nt.Transform, pm.nt.Joint):
            attr (str):
            blender (float, int, pm.Attribute):
            extra_part (str):

        Returns (pm.Attribute): blended value double3 attributes

        """
        blend = self._create_node(MayaNodeType.BLEND_COLORS, extra_part=extra_part)
        pm.connectAttr(f'{item_a}.{attr}', blend.color1)
        pm.connectAttr(f'{item_b}.{attr}', blend.color2)
        if isinstance(blender, pm.Attribute):
            pm.connectAttr(blender, blend.blender)
        else:
            blend.blender.set(blender)
        return blend.output

    def _limit_non_twist_rotations(self):
        """
        Set given parent's bend_extreme_anim_nulls rotation limits, except for
        the aim_axis.
        """
        settings = []
        for axis in AXES_VEC:
            LOGGER.info(f'self.abs_aim_vector: {self.abs_aim_vector}')
            LOGGER.info(f'axis: {axis}')
            LOGGER.info(f'self.abs_aim_vector == axis: '
                        f'{self.abs_aim_vector == axis}')
            if tuple(self.abs_aim_vector) == tuple(axis):
                # do not limit the aim_axis rotation to allow twist
                value = ()
            else:
                value = (0, 0)
            settings.append(value)
        LOGGER.info(f'twist limit settings: {settings}')
        set_limits(self.parent.bend_extreme_anim_nulls[-1], 'r', settings)

    def _constrain_parent_last_bend_extreme_anim_null(self):
        """
        Constrain last bend extreme anim null with first hand skin joint.
        Mostly to perform twist rotation.
        """
        # pm.connectAttr(self.skin_joints[0].ry,
        #                self.parent.bend_extreme_anim_nulls[-1].ry)
        pm.parentConstraint(self.skin_joints[0],
                            self.parent.bend_extreme_anim_nulls[-1], mo=True)

    def _create_children_anims_anchor(self):
        """
        Create a null that follows the last skin joint, so that controllers
        can parent to it and follow the limbs, whether it's in Ik or Fk mode.
        Better to use on limbs without ik-fk switch, but with ik-fk parent.
        """
        tip_joint = self.skin_joints[-1]
        try:
            if self.tip_joint:
                tip_joint = self.tip_joint
        except MissingLimbModelAttributeError as e:
            LOGGER.warn(str(e))
        matrix = pm.xform(tip_joint, q=True, ws=True, matrix=True)
        self.children_anims_anchor = self._create_null(
            Ae.CHILDREN_ANIMS_ANCHOR,
            parent=self.last_root_controller,
            matrix=matrix)
        pm.parentConstraint(tip_joint, self.children_anims_anchor)
        pm.connectAttr(tip_joint.s, self.children_anims_anchor.s)

    def _get_length_attr(self, start_transform, end_transform, extra_part=''):
        """
        Create a distance between node from start_transform to end_transform
        and return the new distance attribute.
        Args:
            start_transform (pm.nt.Transform): transform to start getting
                                               distance from.
            end_transform (pm.nt.Transform): transform to end getting distance
                                            from.
            extra_part (str): increment suffix

        Returns (pm.Attribute): distance attribute that dynamically expresses
                                the distance between start_transform and
                                end_transform.
        """
        distance_node = self._create_node(MayaNodeType.DISTANCE_BETWEEN,
                                          extra_part=extra_part)
        pm.connectAttr(start_transform.worldMatrix[0], distance_node.inMatrix1)
        pm.connectAttr(end_transform.worldMatrix[0], distance_node.inMatrix2)
        return distance_node.distance

    def _get_quotient_attr(self, dividend: str, divisor: str,
                           extra_part: str=None) -> str:
        """
        Create a multiplyDivide node to divide dividend by divisor and
        return quotient attribute.
        Args:
            dividend: numeric attribute name
            divisor: numeric attribute name
            extra_part: optional name part

        Returns:
            Quotient attribute name


        """
        md = self._create_node(MayaNodeType.MULTIPLY_DIVIDE,
                               extra_part=extra_part)
        cmds.setAttr(f'{md}.operation', 2)  # set to divide mode
        cmds.connectAttr(dividend, f'{md}.input1X')
        cmds.connectAttr(divisor, f'{md}.input2X')
        return f'{md}.outputX'

    def _get_stretch_ratio_attr(self, length_attr: Attribute,
                                default_length_attr: Attribute,
                                extra_part: str=None) -> Attribute:
        """
        Creates nodes to divide given length_attr's value, by given
        total_length value and return the resulting value attribute.
        Args:
            length_attr: length attribute (e.g.: shoulder to elbow, elbow to
            wrist, hip to knee, etc...)
            default_length_attr: default length when not squashed or stretched.
            extra_part:

        Returns:
            new stretch_ratio attribute
        """
        if extra_part is None:
            extra_part = ''

        md = self._create_node(MayaNodeType.MULTIPLY_DIVIDE,
                               extra_part=extra_part)
        md.operation.set(2)  # set to divide mode
        pm.connectAttr(length_attr, md.input1X)
        pm.connectAttr(default_length_attr, md.input2X)
        return md.outputX

    def _get_mass_conservation_attr(self, stretch_ratio_attr):
        """
        Return an attribute that allows mass conservation when used in combination
        with input stretch_ratio_attr
        output = 1/input^0.5
        Args:
            stretch_ratio_attr:

        Returns:

        """
        inv_sqrt_md = self._create_node(MayaNodeType.MULTIPLY_DIVIDE,
                                        extra_part='inv_sqrt')
        inv_sqrt_md.operation.set(3)
        inv_sqrt_md.input2X.set(-0.5)
        pm.connectAttr(stretch_ratio_attr, inv_sqrt_md.input1X)
        return inv_sqrt_md.outputX

    def _get_global_scaled_length_attr(self, default_length_attr,
                                       global_scale_attr):
        """

        Args:
            default_length_attr (pm.Attribute):
            global_scale_attr (pm.Attribute):

        Returns (pm.Attribute): multiplied attribute

        """
        mdl = self._create_node(MayaNodeType.MULT_DOUBLE_LINEAR,
                                extra_part='global_scaled_length')
        pm.connectAttr(default_length_attr, mdl.input1)
        pm.connectAttr(global_scale_attr, mdl.input2)
        return mdl.output

    def _get_optional_mass_comp_attr(self, mass_comp_system_attr):
        """
        :param mass_comp_system_attr: attribute that always holds the value
        of mass compensation of the system.
        :return: resulting attribute that is equal to:
        - Default Value (1.0) if mass_comp_anim == 0.
        - mass_comp_system if mass_comp_anim == 1.
        """
        default_value = 1.0
        blend_colors = self._create_node(MayaNodeType.BLEND_COLORS,
                                         extra_part='mass_comp')
        pm.connectAttr(mass_comp_system_attr, blend_colors.color1R)
        # pm.connectAttr(, bend_colors.color2R)
        blend_colors.color2R.set(default_value)
        pm.connectAttr(self.mass_comp_amount_attr, blend_colors.blender)
        self.optional_mass_comp_node = blend_colors
        element = self.get_element(Ae.OPTIONAL_MASS_COMP_NODE)
        return blend_colors.outputR

    def _get_optional_stretch_ratio_attr(self, stretch_ratio_system_attr,
                                         blender=0.0):
        """
        :param stretch_ratio_system_attr: attribute that always holds the value
        of stretch ratio of the system.
        :return: resulting attribute that is equal to:
        - Default Value (1.0) if stretch_ratio_anim == 0.
        - stretch_ratio_system if stretch_ratio_anim == 1.
        """
        default_stretch_value = 1.0
        blend_colors = self._create_node(MayaNodeType.BLEND_COLORS,
                                         extra_part='stretch_ratio')
        pm.connectAttr(stretch_ratio_system_attr, blend_colors.color1R)
        # pm.connectAttr(, bend_colors.color2R)
        blend_colors.color2R.set(default_stretch_value)

        # pm.connectAttr(self.limb_stretch_amount_attr, blend_colors.blender)
        # Force stretch to 1 since bend doesn't work that well without it.
        if type(blender) is pm.Attribute:
            pm.connectAttr(blender, blend_colors.blender)
        else:
            blend_colors.blender.set(blender)

        return blend_colors.outputR

    @abstractmethod
    def build(self):
        raise NotImplementedError('Please implement the method first.')
