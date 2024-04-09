from smks_core.maya.rigging.pymonk.limbs.settings.body_limbs.metacarpals import \
    Metacarpals


class RingMetacarpal(Metacarpals):
    def __init__(self):
        super().__init__()
        self.graph_offset = [2, -1]
        self.offset = (1.25, -.5, -1.15)
        self.length = 3
