# Import necessary modules
from smks_core.src.maya.naming_conventions.naming_convention import \
    NamingConvention
from smks_core.tests._maya_fixtures import maya_scene
from smks_core.tests._fixtures import asset, root_limb_model, root_limb


def test_asset(maya_scene, asset):
    from smks_core.src.pymonk.asset import Asset
    assert isinstance(asset, Asset), (
        f'Expected an asset of type MayaAsset, got: {asset} of type: '
        f'{type(asset)}.')


def test_asset_model(maya_scene, asset):
    from smks_core.src.pymonk.maya.maya_limb_models.maya_limb_model import (
        MayaLimbModel)
    model = asset.root.model
    assert isinstance(model, MayaLimbModel), (
        f'Expected an asset model of type MayaLimbModel, got:{model} of type: '
        f'{type(model)}.')


def test_root_limb_model_name(maya_scene, root_limb_model):
    assert root_limb_model == 'root_limb', (
        f'Expected a root_limb_model named \'root_limb\', got: '
        f'{root_limb_model}, (type: {type(root_limb_model)}).')


def test_root_limb_model_type(maya_scene, root_limb):
    from smks_core.src.pymonk.maya.maya_limb_models.maya_limb_model import MayaLimbModel
    model = root_limb.model
    assert isinstance(model, MayaLimbModel), f'Expected a root_limb with a ' \
                                             f'model of type MayaLimbModel, ' \
                                             f'got: {model} of type ' \
                                             f'{type(model)}.'


def test_asset_root_property(maya_scene, asset):
    from smks_core.src.pymonk.maya.maya_limbs.maya_root_limb import MayaRootLimb
    root = asset.root
    assert isinstance(root, MayaRootLimb), (
        f'Expected an asset.root of type MayaRootLimb {MayaRootLimb}, got: '
        f'{root} (type: {type(root)}).')


def test_naming_convention_property(maya_scene, asset):
    naming_convention = asset.root.naming_convention
    assert isinstance(naming_convention, NamingConvention), (
        f'Expected that asset\'s naming_convention property returns an '
        f'instance of type NamingConvention, got: {naming_convention} of type:'
        f'{type(naming_convention)}.')


def test_build_guides(maya_scene, asset):
    from maya import cmds
    from smks_core.src.pymonk.limbs.settings.tools import get_default_limb_settings
    from smks_core.src.pymonk.maya.limb_tools import add_child_limb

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
    from maya import cmds
    from smks_core.src.pymonk.limbs.settings.tools import get_default_limb_settings
    from smks_core.src.pymonk.maya.limb_tools import add_child_limb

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
    from maya import cmds
    from smks_core.src.pymonk.limbs.settings.tools import get_default_limb_settings
    from smks_core.src.pymonk.maya.limb_tools import add_child_limb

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
    from maya import cmds
    from smks_core.src.pymonk.limbs.settings.tools import get_default_limb_settings
    from smks_core.src.pymonk.maya.limb_tools import add_child_limb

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
    from maya import cmds
    from smks_core.src.pymonk.limbs.settings.tools import get_default_limb_settings
    from smks_core.src.pymonk.maya.limb_tools import add_child_limb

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
