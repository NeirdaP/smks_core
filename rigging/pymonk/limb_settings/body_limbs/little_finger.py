from smks_core.rigging.pymonk.limb_settings.body_limbs.finger import Finger


class LittleFinger(Finger):
    def __init__(self):
        super(LittleFinger, self).__init__()
        self.graph_offset = [60, -100]
        self.offset = (8.5, -1, -5)
        self.length = 10
