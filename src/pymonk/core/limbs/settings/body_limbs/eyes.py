from smks_core.src.maya.enums import MayaColorName
from smks_core.src.pymonk.core.limbs.settings.center_limb_settings import (
    CenterLimbSettings)


class Eyes(CenterLimbSettings):
    def __init__(self):
        super().__init__()
        # Behavior
        self.auto_follow = False

        # Rig Build Settings
        self.fk_parent_switch = True

        # Maya scene coordinates
        self.length = 2

        # QGraphicsScene coordinates
        self.graph_offset = [0, -1.5]

    @property
    def color(self):
        return MayaColorName.YELLOW.value

    @property
    def conditional_guide_builders(self) -> list:
        return [(True, 'EyesGuideBuilder'),]

    @property
    def conditional_post_rig_builders(self) -> list:
        return [(True, 'EyesPostRigBuilder'),]
