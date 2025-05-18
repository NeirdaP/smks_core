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
        self._conditional_guide_builders = [(True, 'EyesGuideBuilder'),]
        self._conditional_post_rig_builders = [(True, 'EyesPostRigBuilder'),]

    @property
    def color(self):
        return MayaColorName.YELLOW.value
