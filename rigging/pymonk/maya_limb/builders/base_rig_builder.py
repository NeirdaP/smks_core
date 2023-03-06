import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.rigging.display import set_auto_color
from smks_core.rigging.pymonk.maya_limb.builders.base_guide_builder import \
    BaseGuideBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_limb_property, item_root_limb_property

from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum

from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    MissingGuidesError, ExistingRigError
from smks_core.rigging.pymonk.maya_limb.builders.base_mod_builder import \
    BaseModBuilder


class BaseRigBuilder(BaseModBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(BaseRigBuilder, self).__init__(pymel_limb, limb_settings)

    test = item_root_limb_property('test', None)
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
        return self.pymel_limb.get_connected_elements(
            AttributesEnum.CONTROLLERS)

    @property
    def fk_controllers(self):
        return self.pymel_limb.get_connected_elements(
            AttributesEnum.CONTROLLERS_FK)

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

    def _create_controllers(self):
        """
        Create skin joints for every guide_joint the limb has
        :return:
        :rtype:
        """
        if self.parent_pymel_limb is None:
            parent = None
        elif not self.parent_controllers:
            # self.init_anim_grp()
            parent = self.global_anim_grp
        else:
            parent = self.parent_controllers[-1]
        for i, skin_jnt in enumerate(self.skin_joints):
            parent = self._create_controller(str(i + 1), parent=parent,
                                             matrix=pm.xform(skin_jnt, q=True,
                                                            ws=True,
                                                            matrix=True))
            pm.parentConstraint(parent, skin_jnt)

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

    def _get_leaders_for_constraint_switch(self, pymel_limb):
        # returns all the elements we need for a constraint switch :
        # all the parent ctrls + World
        # for that we're using a recursive function
        # returns a string list
        if pymel_limb.label == PymonkEnum.ROOT:
            leaders_list = ['World']
            for ctrl in pymel_limb.get_controllers():
                leaders_list.append(ctrl)
            return leaders_list
        else:
            leaders_list = self._get_leaders_for_constraint_switch(
                pymel_limb.get_parent())
            leaders_list.append(pymel_limb.get_controllers()[-1])
            return leaders_list

    def _pre_create(self):
        LOGGER.info('Rigging {}...'.format(self.pymel_limb))
        if not self.guides:
            # raise an error to avoid the creation of guides on top of previous
            # guides
            raise MissingGuidesError(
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

        controller = self.pymel_limb.get_controllers()
        if controller:
            set_auto_color(controller)
        LOGGER.info('{} Rig Done.'.format(self.pymel_limb))
        print('')

    def create(self):
        self._pre_create()
        self._post_create()






