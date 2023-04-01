from smks_core.rigging.pymonk.limb_settings.body_limbs.metacarpals import \
    Metacarpals


class LittleMetacarpal(Metacarpals):
    def __init__(self):
        super(LittleMetacarpal, self).__init__()
        self.graph_offset = [60, -100]
        self.offset = (.75, -1, -2.5)
        self.length = 2.5
