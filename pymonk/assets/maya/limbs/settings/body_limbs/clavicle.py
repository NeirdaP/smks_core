from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import (
    AttributeRegistry as Ae)
from smks_core.pymonk.assets.maya.limbs.settings.side_limb_settings import (
    SideLimbSettings)


class Clavicle(SideLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = [2, 0]
        self.offset = (1, 4, 0)
        self.segments = 1
        self.length = 10
        self.add_ik = True

        self._conditional_rig_builders = [
            (True, 'PreRigBuilder'),
            (Ae.ADD_FK, 'FkRigBuilder'),
            (Ae.IS_FK_CHAIN, 'FkChainRigBuilder'),
            (Ae.ADD_IK, 'SingleIkRigBuilder'),
            (True, 'SkinRigBuilder'),
            (Ae.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            (Ae.FK_PARENT_SWITCH, 'FkParentSwitchRigBuilder'),
            (Ae.IK_PARENT_SWITCH, 'IkParentSwitchRigBuilder'),
            (Ae.ADD_RIBBON, 'RibbonRigBuilder'),
            (True, 'PostRigBuilder'),
        ]
        self._conditional_post_rig_builders = []
