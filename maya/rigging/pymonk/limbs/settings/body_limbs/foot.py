from smks_core.maya.rigging.pymonk.limbs.settings.side_limb_settings import (
    SideLimbSettings)
from smks_core.maya.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum)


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

        self._conditional_rig_builders = [
            (True, 'PreRigBuilder'),
            (AttributesEnum.ADD_FK, 'FkRigBuilder'),
            (AttributesEnum.ADD_IK, 'FootIkRigBuilder'),
            (True, 'SkinRigBuilder'),
            (AttributesEnum.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            (AttributesEnum.IK_PARENT_SWITCH,
             'FootIkParentSpaceSwitchRigBuilder'),
            # (AttributesEnum.RIBBON, 'RibbonRigBuilder')
            (True, 'PostRigBuilder'),
        ]
        self._conditional_post_rig_builders = [
            (True, 'FootHipAimIkPostRigBuilder'),
        ]
