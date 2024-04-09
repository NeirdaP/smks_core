from smks_core.maya.rigging.pymonk.limbs.settings.body_limbs.metacarpals import \
    Metacarpals


class LittleMetacarpal(Metacarpals):
    def __init__(self):
        super().__init__()
        self.graph_offset = [2, -2]
        self.offset = (.75, -1, -2.5)
        self.length = 2.5
        self.cup_factor = 1
