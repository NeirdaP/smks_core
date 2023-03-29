from smks_core.rigging.pymonk.limb_settings.body_limbs.fingers import Fingers


class Toes(Fingers):
    def __init__(self):
        super(Toes, self).__init__()
        self.graph_offset = [0, 40]
        # self.offset = (0, 0, 0)
        # self.up_direction = (0, 1, 0)
        self.direction = (0, -.5, 1)
        self.segments = 1
        self.length = 3
        self.width = self.length * 4
        self.add_ik = True

        # amount of toes required
        self.amount = 1
