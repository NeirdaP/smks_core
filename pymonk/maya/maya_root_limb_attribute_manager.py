from smks_core.pymonk.maya.maya_limb_attribute_manager import (
    MayaLimbAttributeManager)


class MayaRootLimbAttributeManager(MayaLimbAttributeManager):
    def __init__(self, limb):
        super().__init__(limb)
