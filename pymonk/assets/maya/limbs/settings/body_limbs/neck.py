from smks_core.pymonk.assets.maya.limbs.settings.center_limb_settings import \
    CenterLimbSettings


class Neck(CenterLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = [0, -1.5]
        self.offset = (0, 5, 0)
        self.length = 5
        self.add_ribbon = False
        self.sections = 5
