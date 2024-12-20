from smks_core.pymonk.maya.builders.builder_managers.tools import (
    get_builder_manager, get_rig_builder_manager)
from smks_core.pymonk.maya.builders.enums import Category
from smks_core.pymonk.maya.maya_assets.maya_asset_animation_manager import (
    MayaAssetAnimationManager)
from smks_core.pymonk.maya.maya_assets.maya_asset_structure_manager import (
    MayaAssetStructureManager)
from smks_core.pymonk.maya.maya_limbs.maya_root_limb import MayaRootLimb


class AssetManagers(object):
    def __init__(self, root: MayaRootLimb):
        self._root = root

        self._structure = None
        self._animation = None

        # self._guide = None
        # self._mod = None
        # self._rig = None
        # self._post_rig = None

        # self._progress = LimbProgressManager(self.root)

    @property
    def root(self) -> MayaRootLimb:
        return self._root

    @property
    def structure(self):
        if not self._structure:
            self._structure = MayaAssetStructureManager(self.root)
        return self._structure

    @property
    def animation(self):
        if not self._animation:
            self._animation = MayaAssetAnimationManager(self.root)
        return self._animation

    def _actorize_msh_grp(self):
        builder_manager_type = get_rig_builder_manager()
        builder_manager = builder_manager_type()
        builder_manager.actorize_msh_grp(self.root, mode=None)

    def _delete_protected_groups(self):
        builder_manager_type = get_rig_builder_manager()
        builder_manager = builder_manager_type()
        builder_manager.delete_protected_groups(self.root)
