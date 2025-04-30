from smks_core.src.pymonk.core.assets.asset import Asset
from smks_core.src.pymonk.core.assets.utils import (select_all_asset_controllers,
                                                    reset_all)
from smks_core.src.python.object_types import check_type


class AssetAnimationWrapper:
    """
    Concern: Provide a class to handle all animation related actions on an
    asset such as:
    - selection all animation controllers
    - reset all animation controllers
    """
    def __init__(self, asset: Asset):
        check_type(asset, Asset, 'asset')
        self._asset = asset

    # region Public Methods
    def select_all(self):
        """
        Select all asset's controllers
        """
        select_all_asset_controllers(self._asset)

    def reset_all(self):
        """
        Reset all asset's controllers
        """
        reset_all(self._asset)
    # region Private Methods
