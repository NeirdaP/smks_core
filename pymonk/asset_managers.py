from enum import Enum
from typing import Type

from smks_core.pymonk.maya.builders.builder_managers.\
    maya_limb_guide_builder_manager import MayaLimbGuideBuilderManager
from smks_core.pymonk.maya.builders.builder_managers.\
    maya_limb_mod_builder_manager import MayaLimbModBuilderManager
from smks_core.pymonk.maya.builders.builder_managers.\
    maya_limb_post_rig_builder_manager import MayaLimbPostRigBuilderManager
from smks_core.pymonk.maya.builders.builder_managers.\
    maya_limb_rig_builder_manager import MayaLimbRigBuilderManager
from smks_core.pymonk.maya.maya_assets.maya_asset_animation_manager import (
    MayaAssetAnimationManager)
from smks_core.pymonk.maya.maya_assets.maya_asset_structure_manager import (
    MayaAssetStructureManager)
from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.pymonk.maya.maya_limbs.maya_root_limb import MayaRootLimb

class PartBuilder(Enum):
    GUIDE = MayaLimbGuideBuilderManager
    MOD = MayaLimbModBuilderManager
    RIG = MayaLimbRigBuilderManager
    POST_RIG = MayaLimbPostRigBuilderManager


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

    # @property
    # def guide(self) -> Type[MayaLimbGuideBuilderManager]:
    #     if not self._guide:
    #         self._guide = MayaLimbGuideBuilderManager
    #     return self._guide

    # @property
    # def mod(self) -> Type[MayaLimbModBuilderManager]:
    #     if not self._mod:
    #         self._mod = MayaLimbModBuilderManager
    #     return self._mod

    # @property
    # def rig(self) -> Type[MayaLimbRigBuilderManager]:
    #     if not self._rig:
    #         self._rig = MayaLimbRigBuilderManager
    #     return self._rig
    #
    # @property
    # def post_rig(self) -> Type[MayaLimbPostRigBuilderManager]:
    #     if not self._post_rig:
    #         self._post_rig = MayaLimbPostRigBuilderManager
    #     return self._post_rig

    def build_limb(self, limb: MayaLimb, part_builder: PartBuilder,
                   recursive: bool=None):
        builder_manager_type = part_builder.value
        builder_manager = builder_manager_type(limb)
        builder_manager.build()

        if recursive:
            for child in limb.children:
                self.build_limb(child, part_builder, recursive)

    def actorize_msh_grp(self, limb: MayaLimb):
        builder_manager_type = PartBuilder.RIG.value
        builder_manager = builder_manager_type(limb)
        builder_manager.actorize_msh_grp()

    def unbuild_limb(self, limb: MayaLimb, part_builder: PartBuilder,
                     recursive: bool=None):
        builder_manager_type = part_builder.value
        builder_manager = builder_manager_type(limb)
        builder_manager.delete()
