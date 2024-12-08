from smks_core.pymonk.limbs.limb import Limb
from smks_core.pymonk.limbs.settings.limb_exceptions import AssetNameError
from smks_core.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.pymonk.maya.builders.limb_initializers.limb_initializer import (
    LimbInitializer)


class RootLimbInitializer(LimbInitializer):
    def __init__(self, root_limb: Limb, limb_settings):
        super().__init__(root_limb, limb_settings)
        asset_name = limb_settings.asset_name
        if not asset_name:
            raise AssetNameError('A RootLimb must be given an asset_name.')

        self.limb.attribute.add(LimbAttribute.ASSET_NAME)
        root_limb.asset_name = asset_name
