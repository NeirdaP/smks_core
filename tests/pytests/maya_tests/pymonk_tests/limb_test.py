from smks_core.pymonk.assets.maya.limbs.settings.body_limbs import Root
from smks_core.pymonk.assets.maya.limbs.settings.limb_settings_registry import \
    LimbSettingsRegistry
from .._maya_fixtures import maya_scene
from ._fixtures import asset


def test_limb_model_type(maya_scene, asset):
    from smks_core.pymonk.assets.maya.limbs.models.maya_limb_model import (
        MayaLimbModel)
    cog_limb_settings = LimbSettingsRegistry.get_limb_settings('cog')
    cog_limb = asset.add_child_limb(asset, limb_settings=cog_limb_settings)
    model = cog_limb.model
    assert isinstance(model, MayaLimbModel), (f'Expected a root_limb with a '
                                              f'model of type MayaLimbModel, '
                                              f'got: {model} of type '
                                              f'{type(model)}.')


def test_custom_limb_model_type(maya_scene, asset):
    from smks_core.pymonk.assets.maya.limbs.models.maya_limb_model import (
        MayaLimbModel)
    test_limb_settings = LimbSettingsRegistry.get_limb_settings('test',
                                                                build_type='custom')
    test_limb = asset.add_child_limb(asset, limb_settings=test_limb_settings)
    model = test_limb.model
    assert isinstance(model, MayaLimbModel), (f'Expected a root_limb with a '
                                              f'model of type MayaLimbModel, '
                                              f'got: {model} of type '
                                              f'{type(model)}.')
    assert test_limb.type == 'test', ('Expected a custom_limb of type test, '
                                      f'got: {test_limb.type}')
    assert test_limb.build_type == 'test', ('Expected a custom_limb of '
                                            'build_type custom, '
                                            f'got: {test_limb.build_type}')

def test_limb_types_are_identical(maya_scene, asset):
    limbs = [asset, ]
    for limb_settings_type in LimbSettingsRegistry.limb_types():
        if limb_settings_type is not Root:
            print(f'limb_settings_type: {limb_settings_type}')
            limb_settings = limb_settings_type()
            print(f'limb_settings: {limb_settings}')
            limb = asset.add_child_limb(asset, limb_settings)
            print(f'Created limb: {limb}')
            limbs.append(limb)
