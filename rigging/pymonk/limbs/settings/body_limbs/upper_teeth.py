from smks_core.rigging.pymonk.limbs.settings.center_limb_settings import \
    CenterLimbSettings


class UpperTeeth(CenterLimbSettings):
    def __init__(self):
        super(UpperTeeth, self).__init__()
        self.graph_offset = [0, 1.5]
        self.segments = 1
        self.offset = (0, 5, 0)
        self.length = 2
        self.direction = (0, 1, 0)
        self.up_direction = (0, 0, -1)
        self.add_ribbon = False
        self.sections = 5
