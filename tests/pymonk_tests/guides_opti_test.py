import pytest
import maya.standalone
maya.standalone.initialize()

from smks_core.rigging.pymonk.limb_settings import LimbSettings
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME
from smks_core.rigging.pymonk.asset_controller import AssetController


@pytest.fixture(scope='session')
def maya_scene():
    import maya.cmds as cmds

    # Create a new Maya scene
    cmds.file(new=True, force=True)

    # Set up the scene with some objects
    asset_controller = AssetController()
    root_limb = asset_controller.create_asset(
        asset_name='TestAsset',
        naming_convention_name=DEFAULT_NAMING_CONVENTION_NAME)
    valid_type = 'cog'
    child_limb_settings = LimbSettings.get_from_name(valid_type)
    asset_controller.add_child_limb_of_type(root_limb, child_limb_settings)
    asset_controller.recursive_build_limb_guides(root_limb)

    yield

    # Clean up the scene after the tests
    cmds.file(new=True, force=True)


@pytest.fixture(scope='function')
def asset_controller():
    _asset_controller = AssetController()
    assert isinstance(_asset_controller, AssetController)
    return _asset_controller


@pytest.fixture(scope='function')
def root_limb(asset_controller):
    _root_limb = asset_controller.root_pymel_limb
    assert str(_root_limb) == 'root_limb'
    return _root_limb


@pytest.fixture(scope='function')
def cog_limb(root_limb):
    _cog_limb = root_limb.get_children()[0]
    assert str(_cog_limb) == 'cog_limb'
    return _cog_limb


@pytest.mark.parametrize('guide_index, expected_name', [(0, 'position_guide'),
                                                        (1, 'traj_guide'),
                                                        (2, 'fly_guide')])
def test_root_guide_name(maya_scene, root_limb, guide_index, expected_name):
    _root_guides = root_limb.get_guides()
    assert str(_root_guides[guide_index]) == expected_name


def test_root_has_children(maya_scene, root_limb):
    assert root_limb.get_children()


def test_child_type_is_cog(maya_scene, root_limb):
    for child in root_limb.get_children():
        assert child.otherType.get() == 'cog'


@pytest.mark.parametrize('guide_index, expected_name', [(0, 'cog_guide'),
                                                        (1, 'cog_tip_guide'),
                                                        (2, 'cog_up_guide')])
def test_cog_guide_name(maya_scene, cog_limb, guide_index, expected_name):
    cog_guides = cog_limb.get_guides()
    assert str(cog_guides[guide_index]) == expected_name


def test_rebuild_guide(maya_scene, cog_limb, asset_controller):
    import pymel.core as pm

    guides = cog_limb.get_guides()
    stored_positions = [pm.xform(_, q=True, ws=True, t=True) for _ in guides]
    assert isinstance(asset_controller, AssetController), f'asset_controller ' \
                                                          f'{asset_controller}'\
                                                          f' is not an ' \
                                                          f'instance of ' \
                                                          f'AssetController'
    asset_controller.recursive_delete_limb_guides(cog_limb)
    asset_controller.recursive_build_limb_guides(cog_limb)
    rebuilt_cog_limb = cog_limb.root.get_children()[0]
    rebuilt_guides = rebuilt_cog_limb.get_guides()

    for rebuilt_guide, stored_position in zip(rebuilt_guides, stored_positions):
        current_position = pm.xform(rebuilt_guide, q=True, ws=True, t=True)
        assert current_position == stored_position
