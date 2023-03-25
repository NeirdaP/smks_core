from smks_core.rigging.pymonk.limb_settings.limb_exceptions import \
    AssetNameError
from smks_core.rigging.pymonk.maya_limb.builders.limb_initializers\
    .base_limb_initializer \
    import BaseLimbInitializer


class RootLimbInitializer(BaseLimbInitializer):

    def set_asset_name(self, asset_name):
        if not asset_name:
            raise AssetNameError('Expected an asset_name, got {}'.format(
                asset_name))
        self.pymel_limb.set_asset_name(asset_name)

    def __init__(self, pymel_limb, limb_settings, asset_name):
        super(RootLimbInitializer, self).__init__(pymel_limb, limb_settings,
                                                  global_index=0)
        self.set_asset_name(asset_name)
