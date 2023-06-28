from smks_core.rigging.pymonk.limb_settings.base_limbs.base_center_limb \
    import BaseCenterLimb
from smks_core.rigging.pymonk.maya_limb.builders.guide_builders.\
    eyes_guide_builder import EyesGuideBuilder
from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum


class Eyes(BaseCenterLimb):
    def __init__(self):
        super(Eyes, self).__init__()
        self.graph_offset = [0, -1.5]
        self.fk_orient_switch = False
        self.fk_parent_switch = True
        self.ik_parent_switch = False
        self.auto_follow = False
        self.length = 2

    @property
    def color(self):
        return PymonkEnum.YELLOW

    def get_guide_builder(self, pymel_limb):
        return EyesGuideBuilder(pymel_limb, self)
