from smks_core.maya.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum)
from smks_core.maya.rigging.pymonk.limbs.settings.center_limb_settings import (
    CenterLimbSettings)
from smks_core.maya.rigging.pymonk.settings.pymonk_enum import PymonkEnum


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
            (AttributesEnum.ADD_FK, 'FkRigBuilder'),
            (AttributesEnum.IS_FK_CHAIN, 'FkChainRigBuilder'),
            (AttributesEnum.ADD_IK, 'IkRigBuilder'),
            (True, 'HeadSkinRigBuilder'),
            (AttributesEnum.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            (AttributesEnum.FK_PARENT_SWITCH, 'FkParentSwitchRigBuilder'),
            (AttributesEnum.IK_PARENT_SWITCH, 'IkParentSwitchRigBuilder'),
            (AttributesEnum.ADD_RIBBON, 'RibbonRigBuilder'),
            (True, 'PostRigBuilder'),
        ]
        self._conditional_post_rig_builders = [(True, 'FkStretchRigBuilder'),]

    @property
    def color(self):
        return PymonkEnum.GREEN
