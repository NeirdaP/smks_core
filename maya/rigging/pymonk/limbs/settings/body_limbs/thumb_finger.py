from smks_core.maya.rigging.pymonk.limbs.settings.body_limbs.finger import Finger


class ThumbFinger(Finger):
    def __init__(self):
        super().__init__()
        self.graph_offset = [2, 3]
        self.offset = (2, -3, 5)
        self.up_direction = (0, -1, 0)
        self.segments = 3
        self.length = 10
        self.curl_min = 0
        self.curl_max = 30
        self.cup_factor = 1
