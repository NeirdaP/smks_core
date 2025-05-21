from smks_core.src.pymonk.core.limbs.settings.side_limb_settings import (
    SideLimbSettings)
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)


class Foot(SideLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = [0, 2]
        self.offset = (0, 0, 0)
        self.segments = 1
        self.length = 4
        self.direction = (0, -.5, 1)
        self.up_direction = (0, 1, 0)
        self.width = self.length * .66
        self.add_ik = True
        self.ik_parent_switch = True

    @property
    def conditional_rig_builders(self) -> list:
        return [
            (True, 'PreRigBuilder'),
            (LimbAttribute.ADD_FK, 'FkRigBuilder'),
            (LimbAttribute.ADD_IK, 'FootIkRigBuilder'),  # Foot Specific
            (True, 'SkinRigBuilder'),
            (LimbAttribute.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            (LimbAttribute.IK_PARENT_SWITCH,
             'FootIkParentSpaceSwitchRigBuilder'),  # Foot Specific
            # (AttributesEnum.RIBBON, 'RibbonRigBuilder')
            (True, 'PostRigBuilder'),
        ]

    @property
    def conditional_post_rig_builders(self) -> list:
        return [
            (True, 'FootHipAimIkPostRigBuilder'),
        ]
