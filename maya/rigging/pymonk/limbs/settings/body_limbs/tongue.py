from smks_core.maya.rigging.pymonk.limbs.settings.center_limb_settings import \
    CenterLimbSettings


class Tongue(CenterLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = [0, 4]
        self.graph_direction = (0, 1)
        self.segments = 3
        self.offset = (0, 5, 0)
        self.length = 5
        self.direction = (0, 0, 1)
        self.up_direction = (0, 1, 0)
        self.add_ribbon = False
        self.is_fk_chain = True
        self.sections = 5
