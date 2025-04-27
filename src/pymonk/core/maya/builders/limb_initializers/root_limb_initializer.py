from smks_core.src.pymonk.core.exceptions.assets import AssetNameError
from smks_core.src.pymonk.core.limbs.limb import Limb
from smks_core.src.pymonk.core.maya.builders.limb_initializers.limb_initializer import (
    LimbInitializer)
from smks_core.src.pymonk.core.maya.limbs.attributes.root_limb_attributes import RootLimbAttribute


class RootLimbInitializer(LimbInitializer):
    def __init__(self, root_limb: Limb, limb_settings):
        super().__init__(root_limb, limb_settings)
        asset_name = limb_settings.asset_name
        if not asset_name:
            raise AssetNameError('A RootLimb must be given an asset_name.')

        self.limb.attribute.add(RootLimbAttribute.ASSET_NAME)
        root_limb.asset_name = asset_name
