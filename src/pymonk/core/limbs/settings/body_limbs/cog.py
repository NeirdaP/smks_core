from smks_core.src.maya.enums import MayaColorName
from smks_core.src.pymonk.core.limbs.settings.center_limb_settings import (
    CenterLimbSettings)
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import \
    LimbAttribute


class Cog(CenterLimbSettings):
    def __init__(self):
        super().__init__()
        self.length = 1

        # Maya scene coordinates
        self.offset = (0, 49, 0)

        # QGraphicsScene coordinates
        self.graph_offset = [0, -7.5]

    @property
    def color(self):
        return MayaColorName.GREEN.value

    @property
    def conditional_rig_builders(self) -> list:
        return [
            (True, 'PreRigBuilder'),
            (LimbAttribute.ADD_FK, 'FkRigBuilder'),
            (LimbAttribute.IS_FK_CHAIN, 'FkChainRigBuilder'),
            (LimbAttribute.ADD_IK, 'IkRigBuilder'),
            (True, 'CogSkinRigBuilder'),
            (LimbAttribute.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            (LimbAttribute.FK_PARENT_SWITCH, 'FkParentSwitchRigBuilder'),
            (LimbAttribute.IK_PARENT_SWITCH, 'IkParentSwitchRigBuilder'),
            (LimbAttribute.ADD_RIBBON, 'RibbonRigBuilder'),
            (LimbAttribute.GEOMETRIES_VISIBILITY_SWITCH,
             'GeometriesVisibilitySwitchRigBuilder'),
            (True, 'PostRigBuilder'), ]
