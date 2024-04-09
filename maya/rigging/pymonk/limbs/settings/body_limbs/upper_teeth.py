from smks_core.maya.rigging.pymonk.limbs.settings.body_limbs.teeth import Teeth


class UpperTeeth(Teeth):
    def __init__(self):
        super().__init__()
        self.graph_offset = [0, 1.5]
        self.offset = (0, 5, 0)
