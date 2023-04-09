from abc import abstractmethod

import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.rigging.create import base_joint, fk_joint, ik_joint
from smks_core.rigging.curve_tools import copy_curve_shape
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders\
    .abstract_rig_builder import AbstractRigBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    ExistingTipJointError
from smks_core.utils.maya.display import set_color
from smks_core.utils.maya import IDENTITY
from smks_core.utils.maya.display import set_color_index
from smks_core.rigging.display import set_auto_color
from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_root_limb_property, item_limb_property

from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum

from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum
from smks_core.utils.maya.shapes import MayaShapes


class BaseRigBuilder(AbstractRigBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(BaseRigBuilder, self).__init__(pymel_limb, limb_settings)
        self._fk_attr = None

    global_scale_null = item_root_limb_property('global_scale_null', None)
    tip_joint = item_limb_property('tip_joint', None)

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
        return self.pymel_limb.get_controllers()

    @property
    def fk_controllers(self):
        return self.pymel_limb.get_fk_controllers()

    @property
    def fk_attr(self):
        if not self._fk_attr:
            self._fk_attr = self.pymel_limb.get_attribute(AttributesEnum.FK)
        return self._fk_attr

    @property
    def parent_fk_controllers(self):
        return self.parent_pymel_limb.get_fk_controllers()

    @property
    def extended_skin_joints(self):
        return self.get_limb_extended_skin_joints(self.pymel_limb)

    fk_anim_grp = item_limb_property('fk_anim_grp', None)

    # @property
    # def global_skin_grp(self):
    #     return self.root.skin_grp
    #
    # @property
    # def global_anim_grp(self):
    #     return self.root.anim_grp

    # @property
    # def guide_joints(self):
    #     return self.pymel_limb.get_guide_joints()

    # @property
    # def controllers(self):
    #     return self.pymel_limb.get_controllers()

    # def init_skin_grp(self):
    #     try:
    #         pm.objExists(self.skin_grp)
    #     except pm.MayaAttributeError as e:
    #         LOGGER.warning(f'{e}. Creating it.')
    #         self.skin_grp = self.create_group('skin')

    def _create_groups(self):
        """
        Create self.ik_anim_grp and self.system_grp.
        """
        #
        # parent = self.global_anim_grp
        # try:
        #     parent_fk_controllers = self.parent_fk_controllers
        #     if parent_fk_controllers:
        #         parent = parent_fk_controllers[-1]
        # except pm.MayaAttributeError as e:
        #     LOGGER.warning(str(e))
        #
        # parent = self._get_first_controller_parent()
        # self.fk_anim_grp = self._create_group(name='fk_anim', parent=parent)
        # pm.connectAttr(self.fk_attr, self.fk_anim_grp.visibility)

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
        LOGGER.info('Creating ik joint...')
        LOGGER.info(f'radius: {radius}')
        joint = ik_joint(matrix=matrix, extra_part=name, parent=parent,
                         radius=radius, **self.naming_args)

        self._initialize_joint_from_pymel_limb(joint)

        self.pymel_limb.connect_multi_element(joint, pymonk_type)
        return joint

    def _create_base_joint(self, name, parent=None, matrix=IDENTITY,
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
                           **self.naming_args)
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
        except (pm.MayaAttributeError, ConnectionError) as e:
            LOGGER.warning(str(e))

        LOGGER.info(f'Creating tip_joint for limb {self.pymel_limb}...')
        source_joints = self.skin_joints
        parent = source_joints[-1]
        matrix = pm.xform(self.tip_guide, q=True, ws=True, matrix=True)
        kwargs = {'name': 'tip', 'parent': parent, 'matrix': matrix}
        self.tip_joint = self._create_base_joint(**kwargs)
        tip_joint = self.tip_joint
        pm.makeIdentity(tip_joint, t=False, r=True, s=True, apply=True)
        tip_joint.jo.set(0, 0, 0)
        tip_joint.r.set(0, 0, 0)
        LOGGER.info(f'{self.pymel_limb} tip_joint: {self.tip_joint}')

    def _create_ik_controller(self, *args, **kwargs):
        kwargs['pymonk_type'] = AttributesEnum.IK_ANIMS
        ik_controller = self._create_controller(*args, **kwargs)
        ik_color = PymonkEnum.SIDE_TO_COLOR_IK.get(
            self.pymel_limb.get_side_name())
        set_color(ik_controller, ik_color)

        return ik_controller

    def _create_skin_joints(self):
        """
        Create skin joints for every guide_joint the limb has
        :return:
        :rtype:
        """
        if self.parent_pymel_limb is None:
            parent = self.global_skin_grp
        elif not self.parent_skin_joints:
            # self.init_skin_grp()
            parent = self.global_skin_grp
        else:
            parent = self.parent_skin_joints[-1]

        LOGGER.info(f'parent OLD: {parent}')
        parent = self._get_best_skin_joint_parent()
        LOGGER.info(f'best_joint_parent: {parent}')

        for i, guide_jnt in enumerate(self.guide_joints):
            joint = self._create_joint(
                str(i + 1), parent=parent,
                matrix=pm.xform(guide_jnt, q=True, ws=True, matrix=True))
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

    def _create_controllers(self):
        """
        Create anim controllers for every guide_joint the limb has

        """
        first_controller_parent = self._get_first_controller_parent()
        try:
            parent = self.fk_anim_grp
        except (pm.MayaAttributeError, ConnectionError) as e:
            LOGGER.warning(str(e))
            parent = first_controller_parent

        controllers = []
        for i, guide_jnt in enumerate(self.guide_joints):
            name = str(i + 1)
            kwargs = {'matrix': pm.xform(guide_jnt, q=True, ws=True,
                                         matrix=True)}
            null = self._create_null(name, parent=parent, **kwargs)
            parent_controller = controllers[-1] if i else \
                first_controller_parent
            controller = self._create_controller(
                name, parent=null, parent_controller=parent_controller,
                **kwargs)
            controllers.append(controller)
            self._duplicate_guide_jnt_shape(guide_jnt, controller)

            # pm.parentConstraint(controller, self.skin_joints[i])
            parent = controller

    # def _reparent_child(self, child_limb):
    #     LOGGER.info('reparent_child')
    #     LOGGER.info('child_limb : {}'.format(child_limb))
    #     child_mirror = False
    #     last_joint_mirror = self.pymel_limb.get_skin_joints()[-1]
    #     last_ctrl_mirror = self.pymel_limb.get_controllers()[-1]
    #     if pm.hasAttr(child_limb, AttributesEnum.SKIN_JOINTS_MIRROR):
    #         child_mirror = True
    #         if pm.hasAttr(self.pymel_limb, AttributesEnum.SKIN_JOINTS_MIRROR):
    #             last_joint_mirror = self.pymel_limb.get_skin_joints_mirror()[-1]
    #             last_ctrl_mirror = self.pymel_limb.get_controllers_mirror()[-1]
    #     # reparent joints
    #     pm.parent(child_limb.get_skin_joints()[0],
    #               self.pymel_limb.get_skin_joints()[-1])
    #
    #     if child_mirror:
    #         pm.parent(child_limb.get_skin_joints_mirror()[0],
    #                   last_joint_mirror)
    #
    #     if child_limb.get_controllers():
    #         child_ctrl_null = pm.listRelatives(
    #             child_limb.get_controllers()[0], p=True)[0]
    #         if pm.getAttr(self.parent_pymel_limb.ik_fk) == 1:
    #             pm.parentConstraint(self.pymel_limb.get_skin_joints()[-1],
    #                                 child_ctrl_null,
    #                                 mo=True)
    #             if child_mirror:
    #                 child_ctrl_null_mirror = pm.listRelatives(
    #                     child_limb.get_controllers_mirror()[0], p=True)[0]
    #                 pm.parentConstraint(last_joint_mirror,
    #                                     child_ctrl_null_mirror,
    #                                     mo=True)
    #         else:
    #             if pm.getAttr(self.pymel_limb.ik_fk) == 0:
    #                 pm.parent(child_ctrl_null,
    #                           self.pymel_limb.get_controllers()[-1])
    #                 if child_mirror:
    #                     child_ctrl_null_mirror = pm.listRelatives(
    #                         child_limb.get_controllers_mirror()[0], p=True)[0]
    #                     pm.parent(child_ctrl_null_mirror, last_ctrl_mirror)

    def _recursive_get_leaders_for_constraint_switch(self, pymel_limb):
        """
        returns all the elements we need for a constraint switch (parent
        controllers + World) through a recursive method.
        :param pymel_limb:
        :type pymel_limb:
        :return: list
        :rtype: list
        """
        if pymel_limb.label == PymonkEnum.ROOT:
            leaders_list = ['World']
            for ctrl in pymel_limb.get_controllers():
                leaders_list.append(ctrl)
            return leaders_list
        else:
            leaders_list = self._recursive_get_leaders_for_constraint_switch(
                pymel_limb.get_parent())
            leaders_list.append(pymel_limb.get_controllers()[-1])
            return leaders_list

    def _parent_children_skin_joints(self):
        """
        Automatically parent skin joints from children PymelLimbs in case of
        single limb rebuild.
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
                child_fk_controllers = child.get_fk_controllers()
                if child_fk_controllers:
                    pm.parent(child_fk_controllers[0],
                              self.pymel_limb.get_best_fk_controller_parent())
            except pm.MayaAttributeError:
                continue

    def _parent_children_elements(self):
        self._parent_children_skin_joints()
        self._parent_children_controllers()

    def _auto_color_controllers(self):
        controllers = self.pymel_limb.get_controllers()
        if controllers:
            set_auto_color(controllers)

    def _post_build(self):
        """
        Display a success message.
        :return:
        :rtype:
        """
        LOGGER.info(
            f'Successfully ran {self.builder_type} on {self.pymel_limb}.')
        print('')

    @abstractmethod
    def build(self):
        raise NotImplementedError('Please implement the method first.')

    @abstractmethod
    def delete(self):
        pass
