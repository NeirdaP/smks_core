from smks_core.src.maya.enums import MayaColorName
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import LimbAttribute
from smks_core.src.pymonk.core.limbs.settings.center_limb_settings import (
    CenterLimbSettings)


class Head(CenterLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = [0, -8]
        # self.color = 'green'
        self.fk_orient_switch = True
        self.auto_follow = False
        self._conditional_guide_builders = [(True, 'HeadGuideBuilder'),]
        self._conditional_rig_builders = [
            (True, 'PreRigBuilder'),
            (LimbAttribute.ADD_FK, 'FkRigBuilder'),
            (LimbAttribute.IS_FK_CHAIN, 'FkChainRigBuilder'),
            (LimbAttribute.ADD_IK, 'IkRigBuilder'),
            (True, 'HeadSkinRigBuilder'),
            (LimbAttribute.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            (LimbAttribute.FK_PARENT_SWITCH, 'FkParentSwitchRigBuilder'),
            (LimbAttribute.IK_PARENT_SWITCH, 'IkParentSwitchRigBuilder'),
            (LimbAttribute.ADD_RIBBON, 'RibbonRigBuilder'),
            (True, 'PostRigBuilder'),
        ]
        self._conditional_post_rig_builders = [(True,
                                                'FkStretchPostRigBuilder'),]

    @property
    def color(self):
        return MayaColorName.GREEN.value
