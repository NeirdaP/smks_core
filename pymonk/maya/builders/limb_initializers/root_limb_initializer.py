from smks_core.pymonk.limbs.limb import Limb
from smks_core.pymonk.maya.attribute_registry import AttributeRegistry
from smks_core.pymonk.maya.builders.limb_initializers.limb_initializer import (
    LimbInitializer)


class RootLimbInitializer(LimbInitializer):
    def __init__(self, root_limb: Limb, limb_settings):
        super().__init__(root_limb, limb_settings)
        asset_name = limb_settings.asset_name
        self.limb.attribute.add(AttributeRegistry.ASSET_NAME)
        root_limb.asset_name = asset_name
