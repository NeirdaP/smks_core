import pprint

from smks_core.src.maya.selection.pymel import select_items
from smks_core.src.pymonk.controllers._pymonk_guides_controller import (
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
        # pprint.pprint(self.asset.get_guides_matrix())
        pprint.pprint(self.asset.root.get_guides_matrices(recursive=True))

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
