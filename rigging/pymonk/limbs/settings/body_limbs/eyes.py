from smks_core.rigging.pymonk.limbs.settings.center_limb_settings \
    import CenterLimbSettings
from smks_core.rigging.pymonk.builders.guide_builders.eyes_guide_builder import EyesGuideBuilder
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class Eyes(CenterLimbSettings):
    def __init__(self):
        super(Eyes, self).__init__()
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
        return PymonkEnum.YELLOW

    def get_guide_builder(self, pymel_limb):
        return EyesGuideBuilder(pymel_limb, self)
