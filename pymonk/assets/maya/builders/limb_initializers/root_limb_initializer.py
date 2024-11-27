from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import (
    AttributeRegistry as Ae)
from smks_core.pymonk.assets.maya.limbs.settings.limb_exceptions import (
    AssetNameError, LimbTypeError)
from smks_core.pymonk.assets.maya.builders.limb_initializers._abstract_limb_initializer import _AbstractLimbInitializer
from smks_core.python.dicts import print_dict


class RootLimbInitializer(_AbstractLimbInitializer):
    def __init__(self, model, limb_settings):
        super().__init__(model, limb_settings)
        asset_name = limb_settings.asset_name
        print_dict(limb_settings.__dict__, 'limb_settings')
        assert asset_name, f'Expected an asset_name, got: {asset_name}.'
        self.set_asset_name(asset_name)

    def set_asset_name(self, asset_name):
        if not asset_name:
            raise AssetNameError(f'Expected an asset_name, got {asset_name}')
        # self.model.set_asset_name(asset_name)
        if not self.is_root:
            raise LimbTypeError(f'Expected a Root limb, got: {self} (type:'
                              f'{self.type}).')
        self.add_attribute(Ae.ASSET_NAME)
        self.set_attribute(Ae.ASSET_NAME, asset_name)
