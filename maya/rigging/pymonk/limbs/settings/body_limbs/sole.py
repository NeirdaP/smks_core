from smks_core.maya.rigging.pymonk.limbs.settings.side_limb_settings \
    import SideLimbSettings
from smks_core.maya.rigging.pymonk.limbs.maya_limbs.model.model_attributes import AttributesEnum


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
            (AttributesEnum.ADD_IK, 'SoleRigBuilder'),
            (AttributesEnum.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            (AttributesEnum.IK_PARENT_SWITCH, 'IkParentSwitchRigBuilder'),
            (True, 'PostRigBuilder'),
        ]
