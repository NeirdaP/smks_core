from smks_core.rigging.pymonk.limbs.settings.center_limb_settings import \
    CenterLimbSettings
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class Head(CenterLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = [0, -8]
        # self.color = 'green'
        self.fk_orient_switch = True
        self.auto_follow = False
        self._conditional_guide_builders = [(True, 'HeadGuideBuilder'),]
        self._conditional_post_rig_builders = [(True, 'FkStretchRigBuilder'), ]

    @property
    def color(self):
        return PymonkEnum.GREEN
