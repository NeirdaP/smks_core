from abc import abstractmethod

import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.rigging.create import base_joint, fk_joint, ik_joint
from smks_core.rigging.curve_tools import copy_curve_shape
from smks_core.rigging.pymonk.builders.rig_builders.abstract_rig_builder \
    import AbstractRigBuilder
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_exceptions import ExistingTipJointError, \
    MissingPymelLimbAttributeError
from smks_core.utils.maya.display import set_color
from smks_core.utils.maya import IDENTITY
from smks_core.utils.maya.display import set_color_index
from smks_core.rigging.display import set_auto_color
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_properties import item_root_limb_property, item_limb_property

from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum

from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_attributes import AttributesEnum
from smks_core.utils.maya.shapes import MayaShapes
from smks_core.utils.python.math_tools import compare_list_values, \
    similar_float_lists


class BaseRigBuilder(AbstractRigBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(BaseRigBuilder, self).__init__(pymel_limb, limb_settings)
        self._fk_attr = None

    global_scale_null = item_root_limb_property('global_scale_null', None)
    skin_global_scale_null = item_limb_property('skin_global_scale_null', None)
    tip_joint = item_limb_property(AttributesEnum.TIP_JOINT, None)
    system_grp = item_limb_property(AttributesEnum.SYSTEM_GRP, None)
    fk_anim_grp = item_limb_property('fk_anim_grp', None)

    @property
    def skin_joints(self):
        return self.pymel_limb.get_skin_joints()

    @property
    def base_skin_joint(self):
        return self.skin_joints[0]

    @property
    def fk_joints(self):
        return self.pymel_limb.get_fk_joints()

    @property
    def controllers(self):
        return self.pymel_limb.get_anims()

    @property
    def fk_anims(self):
        return self.pymel_limb.get_fk_anims()

    @property
    def root_fk_anims(self):
        return self.root.get_fk_anims()

    @property
    def display_anim(self):
        return self.root_fk_anims[0]

    @property
    def fk_attr(self):
        if not self._fk_attr:
            self._fk_attr = self.pymel_limb.get_attribute(AttributesEnum.FK)
        return self._fk_attr

    @property
    def parent_fk_controllers(self):
        return self.parent_pymel_limb.get_fk_anims()

    @property
    def extended_skin_joints(self):
        return self.get_limb_extended_skin_joints(self.pymel_limb)

    def _initialize_limb_system_grp(self):
        try:
            pm.objExists(self.system_grp)
        except MissingPymelLimbAttributeError as e:
            LOGGER.warning(str(e))
            self.system_grp = self._create_group(f'{self.limb_name}_system',
                                                 parent=self.global_system_grp)

    def _create_groups(self):
        """
        Create self.ik_anim_grp and self.system_grp.
        """
        pass

    def _pre_build(self):
        """
        Write a message about running current Builder.
        """
        LOGGER.info(f'Running {self.builder_type} for {self.pymel_limb}...')

    def _create_fk_joint(self, name, parent=None, matrix=IDENTITY, radius=1.0,
                         pymonk_type=AttributesEnum.FK_JOINTS):
        """
        Create a joint named after self.limb_name and self.side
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
        to. Default is AttributesEnum.SKIN_JOINTS (optional)
        :type pymonk_type: str
        :return: joint node
        :rtype: pm.nt.Joint
        """
        joint = fk_joint(matrix=matrix, extra_part=name, parent=parent,
                         radius=radius, **self.naming_args)
        self.pymel_limb.connect_multi_element(joint, pymonk_type)
        return joint

    def _create_ik_joint(self, name, parent=None, matrix=IDENTITY, radius=1.0,
                         pymonk_type=AttributesEnum.IK_JOINTS):
        """
        Create a joint named after self.limb_name and self.side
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
        to. Default is AttributesEnum.SKIN_JOINTS (optional)
        :type pymonk_type: str
        :return: joint node
        :rtype: pm.nt.Joint
        """
        LOGGER.debug('Creating ik joint...')
        LOGGER.debug(f'radius: {radius}')
        joint = ik_joint(matrix=matrix, extra_part=name, parent=parent,
                         radius=radius, **self.naming_args)

        self._initialize_joint_from_pymel_limb(joint)

        self.pymel_limb.connect_multi_element(joint, pymonk_type)
        return joint

    def _create_base_joint(self, name, parent=None, matrix=IDENTITY, radius=1.0,
                           pymonk_type=AttributesEnum.SYSTEM_NODES):
        """
        Create a joint named after self.limb_name and self.side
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
        to. Default is AttributesEnum.SKIN_JOINTS (optional)
        :type pymonk_type: str
        :return: joint node
        :rtype: pm.nt.Joint
        """
        joint = base_joint(matrix=matrix, extra_part=name, parent=parent,
                           radius=radius, **self.naming_args)
        self._initialize_joint_from_pymel_limb(joint)
        self.pymel_limb.connect_multi_element(joint, pymonk_type)
        return joint

    def _create_tip_joint(self):
        """
        Create a base tip joint based on tip_guide's position.
        """
        try:
            if self.tip_joint:
                if pm.objExists(self.tip_joint):
                    raise ExistingTipJointError(f'A Tip joint already exists '
                                                f'for {self.pymel_limb}.')
        except MissingPymelLimbAttributeError as e:
            LOGGER.debug(str(e))

        LOGGER.debug(f'Creating tip_joint for limbs {self.pymel_limb}...')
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
        LOGGER.debug(f'{self.pymel_limb} tip_joint: {self.tip_joint}')

    def _create_ik_anim(self, *args, **kwargs):
        kwargs['pymonk_type'] = AttributesEnum.IK_ANIMS
        ik_anim = self._create_anim(*args, **kwargs)
        ik_color = PymonkEnum.SIDE_TO_COLOR_IK.get(
            self.pymel_limb.get_side_name())
        set_color(ik_anim, ik_color)

        return ik_anim

    def _create_skin_joints(self):
        """
        Create skin joints for every guide_joint the limbs has
        """
        parent = self._get_best_skin_joint_parent()
        LOGGER.debug(f'best_joint_parent: {parent}')

        for i, guide_jnt in enumerate(self.guide_joints):
            kwargs = {
                'matrix': pm.xform(guide_jnt, q=True, ws=True, matrix=True)}
            if parent == self.global_skin_grp:
                self.skin_global_scale_null = self._create_null(
                    f'{str(i + 1)}_skin_global_scale', parent=parent, **kwargs)
                parent = self.skin_global_scale_null
            joint = self._create_joint(str(i + 1), parent=parent, **kwargs)
            joint.radius.set(guide_jnt.radius.get())
            pm.makeIdentity(joint, t=False, r=True, s=True, apply=True)
            parent = joint

    def _duplicate_guide_jnt_shape(self, guide_jnt, controller):
        LOGGER.debug(f'Duplicating shapes from {guide_jnt} to {controller}...')
        source_shapes = guide_jnt.getShapes(type=MayaShapes.NURBS_CURVE)
        destination_shapes = controller.getShapes(type=MayaShapes.NURBS_CURVE)
        for i, source_shape in enumerate(source_shapes):
            source_color_index = source_shape.overrideColor.get()
            if i >= len(destination_shapes):
                destination_shape = self._create_controller_shape(controller)[0]
            else:
                destination_shape = destination_shapes[i]
            copy_curve_shape(source_shape, destination_shape)

            LOGGER.debug(f'Applying source_color_index {source_color_index}, '
                         f'from source_shape {source_shape} to '
                         f'destination_shape {destination_shape}.')
            set_color_index(destination_shape, source_color_index)
            new_index = destination_shape.overrideColor.get()
            LOGGER.debug(f'source_color_index {source_color_index}, new_index'
                         f' {new_index} ')

    def _create_anims(self):
        """
        Create anim controllers for every guide_joint the limbs has

        """
        first_controller_parent = self._get_first_anim_parent()
        try:
            parent = self.fk_anim_grp
        except MissingPymelLimbAttributeError as e:
            LOGGER.debug(str(e))
            parent = first_controller_parent

        anims = []
        for i, guide_jnt in enumerate(self.guide_joints):
            name = str(i + 1)
            kwargs = {'matrix': pm.xform(guide_jnt, q=True, ws=True,
                                         matrix=True)}
            null = self._create_null(name, parent=parent, **kwargs)
            parent_controller = anims[-1] if i else \
                first_controller_parent
            anim = self._create_anim(
                name, parent=null, parent_controller=parent_controller,
                **kwargs)
            anims.append(anim)
            self._duplicate_guide_jnt_shape(guide_jnt, anim)

            parent = anim

    def _parent_children_skin_joints(self):
        """
        Automatically parent skin joints from children PymelLimbs in case of
        single limbs rebuild.
        """
        for child in self.pymel_limb.get_children():
            child_skin_joints = child.get_skin_joints()
            if child_skin_joints:
                pm.parent(child_skin_joints[0], self.skin_joints[-1])

    def _parent_children_controllers(self):
        """
        Automatically parent children PymelLimbs fk controllers in.
        """
        for child in self.pymel_limb.get_children():
            try:
                child_fk_controllers = child.get_fk_anims()
                if child_fk_controllers:
                    pm.parent(child_fk_controllers[0],
                              self.pymel_limb.get_best_fk_anim_parent())
            except MissingPymelLimbAttributeError:
                continue

    def _parent_children_elements(self):
        self._parent_children_skin_joints()
        self._parent_children_controllers()

    def _auto_color_controllers(self):
        controllers = self.pymel_limb.get_anims()
        if controllers:
            set_auto_color(controllers)

    def _post_build(self):
        """
        Display a success message.
        :return:
        :rtype:
        """
        LOGGER.info(f'Successfully ran {self.builder_type} on'
                    f' {self.pymel_limb}.')
        print('')

    @staticmethod
    def _check_orientation(joint):
        orient = pm.xform(joint, q=True, ws=True, ro=True)
        LOGGER.info(f'Comparing orientation of joint: {joint} ({orient}), '
                    f'with (0, 0, 0)...')
        if not all(compare_list_values(orient, (0, 0, 0))):
            message = f'Expected an orient of (0, 0 ,0), got {orient}.'
            LOGGER.warning(message)
            # raise RuntimeError(message)

    @staticmethod
    def _compare_matrices(matrix1, matrix2):
        LOGGER.debug(f'matrix1: {matrix1}')
        LOGGER.debug(f'matrix2: {matrix2}')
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

    @abstractmethod
    def build(self):
        raise NotImplementedError('Please implement the method first.')

    @abstractmethod
    def delete(self):
        pass
