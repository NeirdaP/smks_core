from smks_core.pymonk.assets.maya.limbs.settings.side_limb_settings import (
    SideLimbSettings)
from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import (
    AttributeRegistry)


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
            (AttributeRegistry.ADD_FK, 'FkRigBuilder'),
            (AttributeRegistry.ADD_IK, 'FootIkRigBuilder'),
            (True, 'SkinRigBuilder'),
            (AttributeRegistry.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            (AttributeRegistry.IK_PARENT_SWITCH,
             'FootIkParentSpaceSwitchRigBuilder'),
            # (AttributesEnum.RIBBON, 'RibbonRigBuilder')
            (True, 'PostRigBuilder'),
        ]
        self._conditional_post_rig_builders = [
            (True, 'FootHipAimIkPostRigBuilder'),
        ]
