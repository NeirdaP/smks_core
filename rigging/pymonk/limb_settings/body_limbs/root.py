from smks_core.rigging.pymonk.limb_settings.base_limb import CenterLimb
from smks_core.rigging.pymonk.limb_settings.base_limb.limb_exceptions import \
    AssetNameError


class Root(CenterLimb):
    def __init__(self):
        super(Root, self).__init__()
        self.graph_offset = (0, 0)
        self.offset = (0, 0, 0)
        self.color = 'green'
        self.length = 100
