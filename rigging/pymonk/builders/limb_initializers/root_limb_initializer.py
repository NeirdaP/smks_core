from smks_core.rigging.pymonk.limbs.settings.limb_exceptions import (
    AssetNameError)
from smks_core.rigging.pymonk.builders.limb_initializers.\
    _abstract_limb_initializer import _AbstractLimbInitializer


class RootLimbInitializer(_AbstractLimbInitializer):
    def __init__(self, pymel_limb, limb_settings):
        super().__init__(pymel_limb, limb_settings)
        asset_name = limb_settings.asset_name
        assert asset_name, f'Expected an asset_name, got: {asset_name}.'
        self.set_asset_name(asset_name)

    def set_asset_name(self, asset_name):
        if not asset_name:
            raise AssetNameError(f'Expected an asset_name, got {asset_name}')
        self.pymel_limb.set_asset_name(asset_name)
