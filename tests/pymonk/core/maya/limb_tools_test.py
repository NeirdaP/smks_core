from maya import cmds

from smks_core.src.maya.naming_conventions.maya_naming_convention import \
    MayaNamingConvention
from smks_core.src.pymonk.core.limbs.settings.utils import (
    get_default_limb_settings, get_limb_settings_names, is_custom_build_type)
from smks_core.src.pymonk.core.maya.limb_tools import add_child_limb
from smks_core.src.pymonk.core.maya.maya_limb_models.maya_limb_model import \
    MayaLimbModel
from smks_core.src.pymonk.core.maya.maya_limbs.maya_root_limb import \
    MayaRootLimb
from smks_core.tests._maya_fixtures import maya_scene
from smks_core.tests.pymonk._fixtures import asset, root_limb_model, root_limb


def test_limb_model_type(maya_scene, asset):
    from smks_core.src.pymonk.core.limbs.settings.utils import (
        get_default_limb_settings)
    from smks_core.src.pymonk.core.maya.limb_tools import add_child_limb
    from smks_core.src.pymonk.core.maya.maya_limb_models.maya_limb_model\
        import MayaLimbModel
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


def test_asset_model(maya_scene, asset):
    model = asset.root.model
    assert isinstance(model, MayaLimbModel), (f'Expected an asset model of '
                                              f'type MayaLimbModel, got: '
                                              f'{model} of type: '
                                              f'{type(model)}.')


def test_root_limb_model_name(maya_scene, root_limb_model):
    assert root_limb_model == 'root_limb', (
        f'Expected a root_limb_model named \'root_limb\', got: '
        f'{root_limb_model}, (type: {type(root_limb_model)}).')


def test_root_limb_model_type(maya_scene, root_limb):
    model = root_limb.model
    assert isinstance(model, MayaLimbModel), f'Expected a root_limb with a ' \
                                             f'model of type MayaLimbModel, ' \
                                             f'got: {model} of type ' \
                                             f'{type(model)}.'


def test_asset_root_property(maya_scene, asset):
    root = asset.root
    assert isinstance(root, MayaRootLimb), (
        f'Expected an asset.root of type MayaRootLimb {MayaRootLimb}, got: '
        f'{root} (type: {type(root)}).')


def test_naming_convention_property(maya_scene, asset):
    naming_convention = asset.root.naming_convention
    assert isinstance(naming_convention, MayaNamingConvention), (
        f'Expected that asset\'s naming_convention property returns an '
        f'instance of type NamingConvention, got: {naming_convention} of type:'
        f'{type(naming_convention)}.')


def test_build_guides(maya_scene, asset):

    cog_limb_settings = get_default_limb_settings('cog')
    # cog = asset.structure.add_child_limb(asset,
    #                                      limb_settings=cog_limb_settings)
    root = asset.root
    cog_limb = add_child_limb(root_model_name=root.model.name(), parent=root,
                              limb_settings=cog_limb_settings)
    asset.build_all_guides()
    guides = cmds.ls('*guide')
    assert guides, f'Expected guides, got {len(guides)}: {guides}.'


def test_build_rig(maya_scene, asset):
    cog_limb_settings = get_default_limb_settings('cog')
    # cog = asset.structure.add_child_limb(asset,
    #                                      limb_settings=cog_limb_settings)
    root = asset.root
    cog_limb = add_child_limb(root_model_name=root.model.name(), parent=root,
                              limb_settings=cog_limb_settings)
    asset.build_all_guides()
    asset.build_all_mod()
    asset.build_all_rig()
    anims = cmds.ls('*anim')
    assert anims, f'Expected no anim, got {len(anims)}: {anims}.'


def test_delete_guides(maya_scene, asset):
    asset.delete_all_guides()


def test_delete_limbs_removes_guides(maya_scene, asset):
    cog_limb_settings = get_default_limb_settings('cog')
    # cog = asset.structure.add_child_limb(asset,
    #                                      limb_settings=cog_limb_settings)
    root = asset.root
    cog = add_child_limb(root_model_name=root.model.name(), parent=root,
                         limb_settings=cog_limb_settings)
    asset.build_all_guides()
    asset.delete_all_limbs()
    guides = cmds.ls('*guide')
    assert not guides, f'Expected no guides, got {len(guides)}: {guides}.'


def test_delete_limbs_removes_rig(maya_scene, asset):
    cog_limb_settings = get_default_limb_settings('cog')
    # cog = asset.structure.add_child_limb(asset,
    #                                      limb_settings=cog_limb_settings)
    root = asset.root
    cog = add_child_limb(root_model_name=root.model.name(), parent=root,
                         limb_settings=cog_limb_settings)
    asset.build_all_guides()
    asset.build_all_mod()
    asset.build_all_rig()
    asset.delete_all_limbs(protected_groups=True)
    anims = cmds.ls('*anim')
    assert not anims, f'Expected no anim, got {len(anims)}: {anims}.'


def test_delete_limbs(maya_scene, asset):
    cog_limb_settings = get_default_limb_settings('cog')
    # cog = asset.structure.add_child_limb(asset,
    #                                      limb_settings=cog_limb_settings)
    root = asset.root
    cog = add_child_limb(root_model_name=root.model.name(), parent=root,
                         limb_settings=cog_limb_settings)
    asset.delete_all_limbs()
    joints = cmds.ls(type='joint')
    assert len(joints) == 1, f'Expected only 1 limb joint, got: {joints}.'
    assert str(joints[0]) == 'root_limb', ('Expected only remaining '
                                           f'root_limb, got: {joints[0]}.')
