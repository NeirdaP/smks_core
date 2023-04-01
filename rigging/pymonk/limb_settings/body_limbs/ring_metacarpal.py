from smks_core.rigging.pymonk.limb_settings.body_limbs.metacarpals import \
    Metacarpals


class RingMetacarpal(Metacarpals):
    def __init__(self):
        super(RingMetacarpal, self).__init__()
        self.graph_offset = [110, -50]
        self.offset = (1.25, -.5, -1.15)
        self.length = 3
