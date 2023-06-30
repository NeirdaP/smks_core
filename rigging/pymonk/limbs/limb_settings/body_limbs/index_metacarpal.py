from smks_core.rigging.pymonk.limbs.limb_settings.body_limbs.metacarpals import \
    Metacarpals


class IndexMetacarpal(Metacarpals):
    def __init__(self):
        super(IndexMetacarpal, self).__init__()
        self.graph_offset = [2, 1]
        self.offset = (1.3, -.5, 1.25)
        self.length = 3
