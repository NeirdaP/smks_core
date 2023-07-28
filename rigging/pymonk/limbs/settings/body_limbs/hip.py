from smks_core.rigging.pymonk.limbs.settings.side_limb_settings import \
    SideLimbSettings


class Hip(SideLimbSettings):
    def __init__(self):
        super(Hip, self).__init__()
        self.graph_offset = [2.5, 0]
        self.segments = 1
        self.auto_follow = True
        self.offset = (1, 0, 0)
        self.direction = (1, 0, 0)
        self.up_direction = (0, 1, 0)
        self.length = 2
        self.add_ik = False
        self.fk_orient_switch = False
        self.add_ribbon = False
        self.sections = 5
