from smks_core.src.pymonk.core.limbs.settings.side_limb_settings import (
    SideLimbSettings)
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import LimbAttribute


class _Eyelid(SideLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = [4, -13]
        self.shape_preset = 'HalfMoon'
        self.segments = 1
        self.shape_direction = (0, 1, 0)

        self._conditional_guide_builders = [(True, 'GuideBuilder'), ]
        self._conditional_post_guide_builders = [(True, 'PostGuideBuilder'), ]
        self._conditional_mod_builders = []
        self._conditional_rig_builders = [(True, 'PreRigBuilder'),
            (LimbAttribute.ADD_FK, 'FkRigBuilder'),
            # (LimbAttribute.FOLLOW_EYE, 'EyelidRigBuilder'),
            (LimbAttribute.ADD_FK, 'EyelidRigBuilder'),
            (LimbAttribute.IS_FK_CHAIN, 'FkChainRigBuilder'),
            (LimbAttribute.ADD_IK, 'IkRigBuilder'), (True, 'SkinRigBuilder'),
            (LimbAttribute.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            (LimbAttribute.FK_PARENT_SWITCH, 'FkParentSwitchRigBuilder'),
            (LimbAttribute.IK_PARENT_SWITCH, 'IkParentSwitchRigBuilder'),
            (LimbAttribute.ADD_RIBBON, 'RibbonRigBuilder'),
            (True, 'PostRigBuilder'), ]
        self._conditional_post_rig_builders = []