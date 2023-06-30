from smks_core.rigging.pymonk.limbs.limb_settings.body_limbs.metacarpals import \
    Metacarpals


class MiddleMetacarpal(Metacarpals):
    def __init__(self):
        super(MiddleMetacarpal, self).__init__()
        self.graph_offset = [2, 0]
        self.offset = (1.5, 0, 0)
        self.length = 4
