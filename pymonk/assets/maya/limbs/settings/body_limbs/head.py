from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import (
    AttributeRegistry)
from smks_core.pymonk.assets.maya.limbs.settings.center_limb_settings import (
    CenterLimbSettings)
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum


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
            (AttributeRegistry.ADD_FK, 'FkRigBuilder'),
            (AttributeRegistry.IS_FK_CHAIN, 'FkChainRigBuilder'),
            (AttributeRegistry.ADD_IK, 'IkRigBuilder'),
            (True, 'HeadSkinRigBuilder'),
            (AttributeRegistry.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            (AttributeRegistry.FK_PARENT_SWITCH, 'FkParentSwitchRigBuilder'),
            (AttributeRegistry.IK_PARENT_SWITCH, 'IkParentSwitchRigBuilder'),
            (AttributeRegistry.ADD_RIBBON, 'RibbonRigBuilder'),
            (True, 'PostRigBuilder'),
        ]
        self._conditional_post_rig_builders = [(True, 'FkStretchRigBuilder'),]

    @property
    def color(self):
        return PymonkEnum.GREEN
