from smks_core.pymonk.assets.maya.limbs.settings.side_limb_settings import SideLimbSettings
from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import AttributeRegistry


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

        self._conditional_guide_builders = [(True, 'SoleGuideBuilder'),]
        self._conditional_rig_builders = [
            (True, 'PreRigBuilder'),
            (AttributeRegistry.ADD_IK, 'SoleRigBuilder'),
            (AttributeRegistry.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            (AttributeRegistry.IK_PARENT_SWITCH, 'IkParentSwitchRigBuilder'),
            (True, 'PostRigBuilder'),
        ]
