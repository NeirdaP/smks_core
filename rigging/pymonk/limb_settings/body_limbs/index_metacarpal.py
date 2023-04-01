from smks_core.rigging.pymonk.limb_settings.body_limbs.metacarpals import \
    Metacarpals


class IndexMetacarpal(Metacarpals):
    def __init__(self):
        super(IndexMetacarpal, self).__init__()
        self.graph_offset = [60, 50]
        self.offset = (1.3, -.5, 1.25)
        self.up_direction = (0, 1, 0)
        self.segments = 3
        self.length = 3
