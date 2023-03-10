import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.rigging.attributes import add_scale_attributes
from smks_core.rigging.attributes import create_global_scale_null
from smks_core.rigging.pymonk.maya_limb.builders.base.base_rig_builder import \
    BaseRigBuilder


class RootRigBuilder(BaseRigBuilder):

    def __init__(self, pymel_limb, limb_settings):
        super(RootRigBuilder, self).__init__(pymel_limb, limb_settings)
        self.name_args['core_name'] = ''
        self.naming_args['core_name'] = ''

    def _create_groups(self):
        pass

    def _parent_groups(self):
        pass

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
            parent = self._create_joint(self.controller_names[i], parent=parent,
                                        matrix=pm.xform(guide_jnt, q=True,
                                                       ws=True, matrix=True))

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
            controller = self._create_controller(self.controller_names[i],
                                                 parent=parent,
                                                 matrix=pm.xform(guide_jnt,
                                                                 q=True,
                                                                 ws=True,
                                                                 matrix=True),
                                                 **self.naming_args)
            self._duplicate_guide_jnt_shape(guide_jnt, controller)

            pm.parentConstraint(controller, self.skin_joints[i])
            parent = controller

    def _create_global_scale_null(self):
        self.global_scale_null = self._create_group(
            'global_scale', parent=self.global_system_grp)
        pm.scaleConstraint(self.controllers[0], self.global_scale_null)

    def _pre_create(self):
        LOGGER.info('Rigging {}...'.format(self.pymel_limb))

    def _post_create(self):
        for child in self.pymel_limb.get_children():
            if child.get_skin_joints():
                self._reparent_child(child)

        LOGGER.info('{} Rig Done.'.format(self.pymel_limb))
        print('')

    def create(self):
        self._pre_create()
        self._create_groups()
        self._parent_groups()
        self._create_joints()
        self._create_controllers()
        add_scale_attributes(self.controllers[0])
        self._create_global_scale_null()
        self._post_create()
