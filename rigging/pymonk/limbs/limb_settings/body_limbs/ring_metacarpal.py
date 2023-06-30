from smks_core.rigging.pymonk.limbs.limb_settings.body_limbs.metacarpals import \
    Metacarpals


class RingMetacarpal(Metacarpals):
    def __init__(self):
        super(RingMetacarpal, self).__init__()
        self.graph_offset = [2, -1]
        self.offset = (1.25, -.5, -1.15)
        self.length = 3
