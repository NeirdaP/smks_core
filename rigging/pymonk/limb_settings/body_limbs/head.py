from smks_core.rigging.pymonk.limb_settings.base_limbs.base_center_limb import \
    BaseCenterLimb


class Head(BaseCenterLimb):
    def __init__(self):
        super(Head, self).__init__()
        self.graph_offset = [0, -40]
        self.color = 'green'
        self.orient_switch = 1
