from smks_core.src.pymonk.core.limbs.settings.side_limb_settings import (
    SideLimbSettings)
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)


class Leg(SideLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = [0, 2]
        self.graph_direction = (0, 1)
        self.segments = 2
        self.offset = (0, -4, 0)
        self.direction = (0, -1, 0)
        self.up_direction = (0, 0, 1)
        self.length = 42.5
        self.add_ik = True
        self.fk_orient_switch = True
        self.ik_parent_switch = True
        self.add_ribbon = True

        self.sections = 5
        # self.add_mid_anims = True

    @property
    def conditional_guide_builders(self) -> list:
        return [(True, 'LegGuideBuilder'), ]

    @property
    def conditional_rig_builders(self) -> list:
        return [
            (True, 'PreRigBuilder'),
            (LimbAttribute.ADD_FK, 'FkRigBuilder'),
            (LimbAttribute.ADD_IK, 'LegIkRigBuilder'),
            (True, 'SkinRigBuilder'),
            (LimbAttribute.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            # (AttributesEnum.IK_PARENT_SWITCH, 'IkParentSwitchRigBuilder'),
            # (AttributesEnum.ADD_RIBBON, 'RibbonRigBuilder'),
            (LimbAttribute.ADD_RIBBON, 'LegIkSplineRigBuilder'),
            (True, 'PostRigBuilder'),
        ]

    @property
    def conditional_post_rig_builders(self) -> list:
        return [(
        LimbAttribute.IK_PARENT_SWITCH, 'LegIkParentSwitchPostRigBuilder'), ]