from smks_core.maya.rigging.pymonk.limbs.settings.side_limb_settings import (
    SideLimbSettings)
from smks_core.maya.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum)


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

        self._conditional_rig_builders = [
            (True, 'PreRigBuilder'),
            (AttributesEnum.ADD_FK, 'FkRigBuilder'),
            (AttributesEnum.ADD_IK, 'LegIkRigBuilder'),
            (True, 'SkinRigBuilder'),
            (AttributesEnum.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            # (AttributesEnum.IK_PARENT_SWITCH, 'IkParentSwitchRigBuilder'),
            # (AttributesEnum.ADD_RIBBON, 'RibbonRigBuilder'),
            (AttributesEnum.ADD_RIBBON, 'LegIkSplineRigBuilder'),
            (True, 'PostRigBuilder'),
        ]
        self._conditional_post_rig_builders = [
            (AttributesEnum.IK_PARENT_SWITCH, 'LegIkParentSwitchPostRigBuilder'),
        ]
