from smks_core.maya.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)
from smks_core.maya.rigging.pymonk.limbs.settings.center_limb_settings import (
    CenterLimbSettings)


class Spine(CenterLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = [0, -2]
        self.graph_direction = (0, 1)
        self.segments = 3
        self.length = 20
        self.add_ribbon = True
        self.sections = 5
        self.add_mid_anims = False
        self.auto_follow = True

        self.mass_comp_amount = 1

        self._conditional_rig_builders = [
            (True, 'PreRigBuilder'),
            (Ae.ADD_FK, 'SpineFkRigBuilder'),
            (Ae.IS_FK_CHAIN, 'FkChainRigBuilder'),
            (Ae.ADD_IK, 'IkRigBuilder'),
            (True, 'SpineSkinRigBuilder'),
            (Ae.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            (Ae.FK_PARENT_SWITCH, 'FkParentSwitchRigBuilder'),
            (Ae.IK_PARENT_SWITCH, 'IkParentSwitchRigBuilder'),
            # (Ae.ADD_RIBBON, 'RibbonRigBuilder'),
            (Ae.ADD_RIBBON, 'SpineIkSplineRigBuilder'),
            (True, 'PostRigBuilder'),
        ]
