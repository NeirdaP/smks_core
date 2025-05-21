from smks_core.src.pymonk.core.limbs.settings.side_limb_settings import (
    SideLimbSettings)
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)


class Sole(SideLimbSettings):
    def __init__(self):
        super().__init__()

        self.graph_offset = [0, 1.5]
        self.offset = (0, 0, 0)
        self.segments = 3
        self.length = 7.14
        self.direction = (0, 0, -1)
        self.up_direction = (1, 0, 0)
        self.width = self.length * .66
        self.add_ik = True

    @property
    def conditional_guide_builders(self) -> list:
        return [(True, 'SoleGuideBuilder'),]

    @property
    def conditional_rig_builders(self) -> list:
        return [
            (True, 'PreRigBuilder'),
            (LimbAttribute.ADD_IK, 'SoleRigBuilder'),
            (LimbAttribute.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            (LimbAttribute.IK_PARENT_SWITCH, 'IkParentSwitchRigBuilder'),
            (True, 'PostRigBuilder'),
        ]
