from smks_core.src.pymonk.limbs.settings.tools import (
    get_default_limb_settings, get_limb_settings_names, is_custom_build_type)
from smks_core.src.pymonk.maya.limb_tools import add_child_limb
from smks_core.tests._maya_fixtures import maya_scene
from smks_core.tests._fixtures import asset


def test_limb_model_type(maya_scene, asset):
    from smks_core.src.pymonk.maya.maya_limb_models.maya_limb_model import (
        MayaLimbModel)
    cog_limb_settings = get_default_limb_settings('cog')
    # cog_limb = asset.structure.add_child_limb(asset,
    #                                      limb_settings=cog_limb_settings)
    root = asset.root
    cog_limb = add_child_limb(root_model_name=root.model.name(),
                              parent=root, limb_settings=cog_limb_settings)
    model = cog_limb.model
    assert isinstance(model, MayaLimbModel), (f'Expected a root_limb with a '
                                              f'model of type MayaLimbModel, '
                                              f'got: {model} of type '
                                              f'{type(model)}.')


def test_custom_limb_model_type(maya_scene, asset):
    from smks_core.src.pymonk.maya.maya_limb_models.maya_limb_model import (
        MayaLimbModel)
    test_limb_settings = get_default_limb_settings(
            build_type='custom', limb_label='test')
    # test_limb = asset.structure.add_child_limb(
    #         asset, limb_settings=test_limb_settings)
    root = asset.root
    test_limb = add_child_limb(root_model_name=root.model.name(), parent=root,
                              limb_settings=test_limb_settings)
    model = test_limb.model
    assert isinstance(model, MayaLimbModel), (f'Expected a root_limb with a '
                                              f'model of type MayaLimbModel, '
                                              f'got: {model} of type '
                                              f'{type(model)}.')
    assert test_limb.build_type == 'custom', ('Expected a custom_limb of '
                                              f'build_type custom, got: '
                                              f'{test_limb.build_type}')
    assert test_limb.limb_label == 'test', ('Expected a custom_limb of type '
                                            f'test, got: {test_limb.type}.')


def test_limb_types_are_identical(maya_scene, asset):
    limbs = [asset.root, ]
    for build_type in get_limb_settings_names():
        if build_type != 'root':
            print(f'build_type: {build_type}')
            if is_custom_build_type(build_type):
                limb_settings = get_default_limb_settings(
                        build_type, limb_label=f'test_{build_type}')
            else:
                limb_settings = get_default_limb_settings(build_type)

            print(f'limb_settings: {limb_settings}')
            # limb = asset.structure.add_child_limb(asset, limb_settings)
            root = asset.root
            limb = add_child_limb(root_model_name=root.model.name(),
                                  parent=root, limb_settings=limb_settings)
            print(f'Created limb: {limb}')
            limbs.append(limb)
