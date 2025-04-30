from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.facades.rigging_facade import MayaRiggingFacade
from smks_core.src.pymonk.core.assets.asset import Asset
from smks_core.src.pymonk.core.maya.builders.enums import Category
from smks_core.src.pymonk.core.maya.limb_part_tools.limb_build_tools import \
    build_limb
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb

from smks_core.src.python.object_types import check_type


class AssetBuildWrapper:
    """
    Concern: Provide a class to handle all animation related actions on an
    asset such as:
    - selection all animation controllers
    - reset all animation controllers
    """
    def __init__(self, asset: Asset):
        check_type(asset, Asset, 'asset')
        self._asset = asset
        self._maya = MayaRiggingFacade()

    # region Public Methods
    @undoable
    def build_asset_rig(self):
        self._maya.close_node_editor()
        self._asset.build_all_rig()

    @undoable
    def build_limb_rig(self, limb: MayaLimb):
        self._maya.close_node_editor()
        build_limb(limb, Category.RIG)
        build_limb(limb, Category.POST_RIG)

    # endregion


    # region Private Methods

    # endregion