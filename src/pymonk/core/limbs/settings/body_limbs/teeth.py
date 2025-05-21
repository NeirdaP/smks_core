from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.pymonk.core.limbs.settings.center_limb_settings import (
    CenterLimbSettings)


class Teeth(CenterLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = [0, 6.5]
        self.segments = 1
        self.offset = (0, 5, 0)
        self.length = 2
        self.direction = (0, 1, 0)
        self.up_direction = (0, 0, -1)
        self.add_ribbon = False
        self.sections = 5

    @property
    def conditional_rig_builders(self) -> list:
        return [
            (True, 'PreRigBuilder'),
            (True, 'TeethRigBuilder'),
            (True, 'SkinRigBuilder'),
            (LimbAttribute.GEOMETRIES_VISIBILITY_SWITCH,
             'GeometriesVisibilitySwitchRigBuilder'),
            (True, 'PostRigBuilder')
        ]
