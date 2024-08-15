from smks_core.pymonk.assets.maya.maya_asset import MayaAsset
from smks_core.pymonk.controllers.pymonk_controller import PymonkBaseController


class PycoeurAssetController(PymonkBaseController):
    """
    Asset actions
    """
    def __init__(self, asset):
        super().__init__()
        assert isinstance(asset, MayaAsset), f'Expected an asset, got {asset}.'
        self._asset = asset

    @property
    def asset(self):
        return self._asset

    def select_all(self):
        """
        Select all asset's controllers
        """
        self.select_all_asset_controllers(self.asset)

    def reset_all(self):
        """
        Reset all asset's controllers
        """
        self._reset_all(self.asset)
