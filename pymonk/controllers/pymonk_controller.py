import pprint

import smks_core.maya.selection.pymel
from smks_core.pymonk.controllers._pymonk_guides_controller import (
    _PymonkGuidesController)


class PymonkBaseController(_PymonkGuidesController):
    """
    Class that
    """
    def __init__(self):
        super().__init__()

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/

    def print_guides_matrix_dict(self):
        """
        Print guides matrix dict
        """
        pprint.pprint(self.asset.get_guides_matrix())

    def select_all_asset_controllers(self, asset):
        assert asset, f'Expected an asset, got: {asset}'
        all_asset_controllers = asset.recursive_child_anims
        smks_core.maya.selection.pymel.select_items(all_asset_controllers)
        self.message(f'Selected {len(all_asset_controllers)} animation '
                     f'controllers.')

    def select_all(self):
        """
        Select all asset's controllers
        """
        self.select_all_asset_controllers(self.asset)
