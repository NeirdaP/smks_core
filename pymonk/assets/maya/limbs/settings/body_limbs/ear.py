from smks_core.pymonk.assets.maya.limbs.settings.side_limb_settings import SideLimbSettings
from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import (AttributeRegistry as Ae)


class Ear(SideLimbSettings):
    def __init__(self):
        super().__init__()
        self.sections = 5
        self.segments = 2
        self.length = 5

        # Maya scene coordinates
        self.offset = (8, 0, 0)
        self.up_direction = (0, 0, -1)

        # QGraphicsScene coordinates
        self.graph_offset = [2, 0]
        self._conditional_rig_builders = [
            (True, 'PreRigBuilder'),
            (Ae.ADD_FK, 'EarFkRigBuilder'),
            (Ae.IS_FK_CHAIN, 'FkChainRigBuilder'),
            (Ae.ADD_IK, 'IkRigBuilder'),
            (True, 'SkinRigBuilder'),
            (Ae.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            (Ae.IK_PARENT_SWITCH, 'IkParentSwitchRigBuilder'),
            (Ae.ADD_RIBBON, 'RibbonRigBuilder'),
            (True, 'PostRigBuilder')]
