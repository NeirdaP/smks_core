import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.maya_limb.builders.mod_builders.base_mod_builder import \
    BaseModBuilder

from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_root_limb_property


class RootModBuilder(BaseModBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(RootModBuilder, self).__init__(pymel_limb, limb_settings)

    global_rig_grp = item_root_limb_property('rig_grp', None)
    global_msh_grp = item_root_limb_property('msh_grp', None)
    global_anim_grp = item_root_limb_property('anim_grp', None)
    global_system_grp = item_root_limb_property('system_grp', None)
    global_skin_grp = item_root_limb_property('skin_grp', None)
    guides_root_grp = item_root_limb_property('guides_root_grp', None)

    def _create_groups(self):
        self.global_rig_grp = self._create_global_group('rig_root')
        self.global_msh_grp = self._create_global_group('msh')
        self.global_anim_grp = self._create_global_group('anim')
        self.global_system_grp = self._create_global_group('system')
        self.global_skin_grp = self._create_global_group('skin')
        pm.hide(self.global_system_grp)

    def _parent_groups(self):
        pm.parent(self.global_msh_grp, self.global_rig_grp)
        pm.parent(self.global_anim_grp, self.global_rig_grp)
        pm.parent(self.global_system_grp, self.global_rig_grp)
        LOGGER.info(f'Parenting self.guides_root_grp: {self.guides_root_grp} '
                    f'to self.global_system_grp {self.global_system_grp}...')
        pm.parent(self.guides_root_grp, self.global_system_grp)
        pm.parent(self.global_skin_grp, self.global_system_grp)
        self.root.setParent(self.global_system_grp)

    def build(self):
        LOGGER.info(f'Creating Mod for {self.pymel_limb}...')
        # create the whole mod elements of this limb
        self._create_groups()
        self._parent_groups()

    def delete(self):
        pass
