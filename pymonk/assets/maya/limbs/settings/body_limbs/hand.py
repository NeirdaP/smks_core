from smks_core.pymonk.assets.maya.limbs.settings.side_limb_settings import \
    SideLimbSettings
from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import (
    AttributeRegistry)


class Hand(SideLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = [2, 0]
        self.offset = (0, 0, 0)
        self.segments = 1
        self.length = 1
        self.add_ik = True
        self.ik_parent_switch = True
        self._conditional_rig_builders = [
            (True, 'PreRigBuilder'),
            (AttributeRegistry.ADD_FK, 'FkRigBuilder'),
            (AttributeRegistry.ADD_IK, 'HandIkRigBuilder'),
            (True, 'SkinRigBuilder'),
            (AttributeRegistry.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            (True, 'HandFingersRigBuilder'),
            (True, 'PostRigBuilder'),
        ]
        self._conditional_post_rig_builders = [
            (AttributeRegistry.IK_PARENT_SWITCH, 'HandIkParentSwitchRigBuilder'),
            (True, 'HandClavicleAimIkPostRigBuilder'),
        ]
