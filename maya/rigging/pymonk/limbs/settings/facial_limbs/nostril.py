from smks_core.maya.rigging.pymonk.limbs.settings import SideLimbSettings


class Nostril(SideLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = [1, 0]
        self.shape_preset = 'Arrow4'
        self.segments = 1
        self.shape_direction = (0, 0, 1)
