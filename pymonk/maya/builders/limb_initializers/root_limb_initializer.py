from smks_core.pymonk.maya.attribute_registry import AttributeRegistry
from smks_core.pymonk.limbs.settings.limb_exceptions import (AssetNameError,
                                                             LimbTypeError)
from smks_core.pymonk.maya.builders.limb_initializers.limb_initializer import (
    LimbInitializer)
from smks_core.pymonk.maya.maya_root_limb import MayaRootLimb


class RootLimbInitializer(LimbInitializer):
    def __init__(self, root_limb: MayaRootLimb, limb_settings):
        super().__init__(root_limb, limb_settings)
        asset_name = limb_settings.asset_name
        # self.set_asset_name(asset_name)
        root_limb.asset_name = asset_name

    def set_asset_name(self, asset_name):
        if not asset_name:
            raise AssetNameError(f'Expected an asset_name, got {asset_name}')
        # self.model.set_asset_name(asset_name)
        if not self.is_root:
            raise LimbTypeError(f'Expected a Root limb, got: {self} (type:'
                              f'{self.type}).')
        self.add_attribute(AttributeRegistry.ASSET_NAME)
        self.set_attribute(AttributeRegistry.ASSET_NAME, asset_name)
