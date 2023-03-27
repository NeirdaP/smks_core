from abc import abstractmethod

import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.rigging.create import fk_joint, ik_joint
from smks_core.rigging.curve_tools import copy_curve_shape
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders\
    .abstract_rig_builder import \
    AbstractRigBuilder
from smks_core.utils.maya import IDENTITY
from smks_core.utils.maya.display import set_color_index
from smks_core.rigging.display import set_auto_color
from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_root_limb_property

from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum

from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    NoGuidesError, ExistingRigError
from smks_core.utils.maya.shapes import MayaShapes


class BaseRigBuilder(AbstractRigBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(BaseRigBuilder, self).__init__(pymel_limb, limb_settings)

    global_rig_grp = item_root_limb_property('rig_grp', None)
    global_skin_grp = item_root_limb_property('skin_grp', None)
    global_anim_grp = item_root_limb_property('anim_grp', None)
    global_system_grp = item_root_limb_property('system_grp', None)
    global_scale_null = item_root_limb_property('global_scale_null', None)

    @property
    def skin_joints(self):
        return self.pymel_limb.get_connected_elements(
            AttributesEnum.SKIN_JOINTS)

    @property
    def base_skin_joint(self):
        return self.skin_joints[0]

    @property
    def controllers(self):
        return self.pymel_limb.get_controllers()

    @property
    def fk_controllers(self):
        return self.pymel_limb.get_connected_elements(
            AttributesEnum.FK_CONTROLLERS)

    # @property
    # def skin_joints(self):
    #     return self.pymel_limb.get_skin_joints()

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

    def init_anim_grp(self):
        try:
            pm.objExists(self.global_anim_grp)
        except pm.MayaAttributeError as e:
            LOGGER.warning(f'{e}. Creating it.')
            self.global_anim_grp = self._create_group('anim')

    def _create_fk_joint(self, name, parent=None, matrix=IDENTITY,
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
                         **self.naming_args)
        self.pymel_limb.connect_multi_element(joint, pymonk_type)
        return joint

    def _create_ik_joint(self, name, parent=None, matrix=IDENTITY,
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
        joint = ik_joint(matrix=matrix, extra_part=name, parent=parent,
                         **self.naming_args)
        self.pymel_limb.connect_multi_element(joint, pymonk_type)
        return joint

    def _create_ik_controller(self, *args, **kwargs):
        kwargs['pymonk_type'] = AttributesEnum.IK_CONTROLLERS
        return self._create_controller(*args, **kwargs)

    def _create_joints(self):
        """
        Create skin joints for every guide_joint the limb has
        :return:
        :rtype:
        """
        if self.parent_pymel_limb is None:
            parent = None
        elif not self.parent_skin_joints:
            # self.init_skin_grp()
            parent = self.global_skin_grp
        else:
            parent = self.parent_skin_joints[-1]
        for i, guide_jnt in enumerate(self.guide_joints):
            parent = self._create_joint(str(i + 1), parent=parent,
                                        matrix=pm.xform(guide_jnt, q=True,
                                                        ws=True, matrix=True))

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
        if self.parent_pymel_limb is None:
            parent = None
        elif not self.parent_controllers:
            # self.init_anim_grp()
            parent = self.global_anim_grp
        else:
            parent = self.parent_controllers[-1]
        for i, guide_jnt in enumerate(self.guide_joints):
            controller = self._create_controller(
                str(i + 1), parent=parent, matrix=pm.xform(guide_jnt, q=True,
                                                           ws=True,
                                                           matrix=True))
            self._duplicate_guide_jnt_shape(guide_jnt, controller)

            pm.parentConstraint(controller, self.skin_joints[i])
            parent = controller

    def _reparent_child(self, child_limb):
        LOGGER.info('reparent_child')
        LOGGER.info('child_limb : {}'.format(child_limb))
        child_mirror = False
        last_joint_mirror = self.pymel_limb.get_skin_joints()[-1]
        last_ctrl_mirror = self.pymel_limb.get_controllers()[-1]
        if pm.hasAttr(child_limb, AttributesEnum.SKIN_JOINTS_MIRROR):
            child_mirror = True
            if pm.hasAttr(self.pymel_limb, AttributesEnum.SKIN_JOINTS_MIRROR):
                last_joint_mirror = self.pymel_limb.get_skin_joints_mirror()[-1]
                last_ctrl_mirror = self.pymel_limb.get_controllers_mirror()[-1]
        # reparent joints
        pm.parent(child_limb.get_skin_joints()[0],
                  self.pymel_limb.get_skin_joints()[-1])

        if child_mirror:
            pm.parent(child_limb.get_skin_joints_mirror()[0],
                      last_joint_mirror)

        if child_limb.get_controllers():
            child_ctrl_null = pm.listRelatives(
                child_limb.get_controllers()[0], p=True)[0]
            if pm.getAttr(self.parent_pymel_limb.ik_fk) == 1:
                pm.parentConstraint(self.pymel_limb.get_skin_joints()[-1],
                                    child_ctrl_null,
                                    mo=True)
                if child_mirror:
                    child_ctrl_null_mirror = pm.listRelatives(
                        child_limb.get_controllers_mirror()[0], p=True)[0]
                    pm.parentConstraint(last_joint_mirror,
                                        child_ctrl_null_mirror,
                                        mo=True)
            else:
                if pm.getAttr(self.pymel_limb.ik_fk) == 0:
                    pm.parent(child_ctrl_null,
                              self.pymel_limb.get_controllers()[-1])
                    if child_mirror:
                        child_ctrl_null_mirror = pm.listRelatives(
                            child_limb.get_controllers_mirror()[0], p=True)[0]
                        pm.parent(child_ctrl_null_mirror, last_ctrl_mirror)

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

    def _pre_create(self):
        LOGGER.info('Rigging {}...'.format(self.pymel_limb))
        if not self.guides:
            # raise an error to avoid the creation of guides on top of previous
            # guides
            raise NoGuidesError(
                'No guides exist for this limb, please create them first.')
        # Check if some skin_joints connected to pymel_limb already exist
        if self.pymel_limb.get_skin_joints():
            # raise an error to avoid the creation of guides on top of previous
            # guides
            raise ExistingRigError(
                'Some joints already exist for Limb {}'.format(self.limb_name))

    def _post_create(self):
        for child in self.pymel_limb.get_children():
            if child.get_skin_joints():
                self._reparent_child(child)

        controllers = self.pymel_limb.get_controllers()
        if controllers:
            set_auto_color(controllers)
        # self.set_maya_to_anim_mode()
        LOGGER.info('{} Rig Done.'.format(self.pymel_limb))
        print('')

    @abstractmethod
    def build(self):
        self._pre_create()
        self._post_create()

    @abstractmethod
    def delete(self):
        pass
