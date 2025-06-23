from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.rigging.actor_config import ActorizeMode
from smks_core.src.pymonk.core.enums.pymonk_enum import PymonkEnum
from smks_core.src.pymonk.core.maya.builders.builder_managers.tools import (
    get_rig_builder_manager)
from smks_core.src.pymonk.core.maya.limb_tools import get_child_limb_of_type
from smks_core.src.pymonk.core.maya.maya_assets.maya_asset_animation_manager\
    import MayaAssetAnimationManager
from smks_core.src.pymonk.core.maya.maya_assets.maya_asset_structure_manager\
    import MayaAssetStructureManager
from smks_core.src.pymonk.core.maya.maya_limbs.maya_root_limb import (
    MayaRootLimb)
from smks_core.src.python.object_types import check_type


class AssetManagers(object):
    """
    Manager for Maya Asset sub Controller instances
    """
    def __init__(self, root: MayaRootLimb):
        check_type(root, MayaRootLimb, 'root')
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

    def _actorize_msh_grp(self, mode=ActorizeMode.CONSTRAINTS):
        builder_manager_type = get_rig_builder_manager()
        builder_manager = builder_manager_type()
        cog = get_child_limb_of_type(self.root, PymonkEnum.COG)
        if cog:
            builder_manager.actorize_msh_grp(cog, mode=mode)
        else:
            builder_manager.actorize_msh_grp(self.root, mode=mode)

    @undoable
    def _unactorize_msh_grp(self, mode=ActorizeMode.CONSTRAINTS):
        builder_manager_type = get_rig_builder_manager()
        builder_manager = builder_manager_type()
        builder_manager.unactorize_msh_grp(self.root, mode=mode)

    def _delete_protected_groups(self):
        builder_manager_type = get_rig_builder_manager()
        builder_manager = builder_manager_type()
        builder_manager.delete_protected_groups(self.root)
