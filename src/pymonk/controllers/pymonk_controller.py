from smks_core.src.maya.selection.pymel import select_items
from smks_core.src.pymonk.controllers._pymonk_guides_controller import (
    _PymonkGuidesController)


class PymonkBaseController(_PymonkGuidesController):
    """
    Class that
    """

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/

    def select_all_asset_controllers(self, asset):
        assert asset, f'Expected an asset, got: {asset}'
        all_asset_controllers = asset.recursive_child_anims
        select_items(all_asset_controllers)
        self.message(f'Selected {len(all_asset_controllers)} animation '
                     f'controllers.')

    def select_all(self):
        """
        Select all asset's controllers
        """
        self.select_all_asset_controllers(self.asset)
