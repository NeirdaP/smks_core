from smks_core.rigging.pymonk.limb_settings.base_limb import CenterLimb


class Cog(CenterLimb):
    def __init__(self):
        super(Cog, self).__init__()
        self.graph_offset = [0, -100]
        self.offset = (0, -50, 0)
        self.color = 'green'
        self.length = 0
