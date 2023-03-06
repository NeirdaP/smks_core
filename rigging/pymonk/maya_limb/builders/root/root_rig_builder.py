import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.rigging.attributes import add_scale_attributes
from smks_core.rigging.attributes import create_global_scale_null
from smks_core.rigging.display import set_auto_color
from smks_core.rigging.pymonk.maya_limb.builders.base_rig_builder import \
    BaseRigBuilder


class RootRigBuilder(BaseRigBuilder):

    def __init__(self, pymel_limb, limb_settings):
        super(RootRigBuilder, self).__init__(pymel_limb, limb_settings)

    def _create_groups(self):
        LOGGER.info('Creating RootRig groups...')
        self.global_rig_grp = self._create_global_group('rig_root')
        self.global_anim_grp = self._create_global_group('anim')
        self.global_skin_grp = self._create_global_group('skin')
        self.global_system_grp = self._create_global_group('system')
        pm.hide(self.global_system_grp)

    def _parent_groups(self):
        pm.parent(self.global_system_grp, self.global_rig_grp)
        pm.parent(self.global_skin_grp, self.global_rig_grp)
        pm.parent(self.global_anim_grp, self.global_rig_grp)
        pm.parent(self.global_msh_grp, self.global_rig_grp)

    def _pre_create(self):
        LOGGER.info('Rigging {}...'.format(self.pymel_limb))

    def create(self):
        self._pre_create()
        self._create_groups()
        self._parent_groups()
        self._create_controllers()
        LOGGER.info(f'self.pymel_limb: {self.pymel_limb}')
        controller = self.pymel_limb.get_controllers()
        add_scale_attributes(self.controllers[0])
        self.global_scale_null = create_global_scale_null(
            pos_anim=self.controllers[-1])
        if controller:
            set_auto_color(controller)
        self._post_create()
