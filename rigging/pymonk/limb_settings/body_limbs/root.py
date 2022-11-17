from smks_core.rigging.pymonk.limb_settings.base_limb import CenterLimb
from smks_core.rigging.pymonk.limb_settings.base_limb.limb_exceptions import \
    AssetNameError


class Root(CenterLimb):
    def __init__(self, asset_name=None):
        super(Root, self).__init__()
        self.graph_offset = (0, 0)
        self.offset = (0, 0, 0)
        self.color = 'green'
        self.asset_height = 100
        if not asset_name:
            raise AssetNameError('Please specify an asset_name')
        self.asset_name = asset_name
