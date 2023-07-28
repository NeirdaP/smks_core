import pytest
import maya.standalone
maya.standalone.initialize()

from smks_core.rigging.pymonk.limbs.settings import LimbSettingsManager
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME
from smks_core.rigging.pymonk.assets.asset_controller import AssetController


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
    child_limb_settings = LimbSettingsManager.get_from_name(valid_type)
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
    _root_limb = asset_controller.root_limb_model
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
    guide = cog_guides[guide_index]
    assert str(guide) == expected_name, f'Expected name: {expected_name}, ' \
                                        f'for cog_guide #{guide_index}, ' \
                                        f'got {guide}.'


# @pytest.mark.parametrize('limb_attr', ['direction', 'up_direction', 'length'])
def abstract_check_limb_direction_after_guide_delete(maya_scene, cog_limb,
                                                     asset_controller,
                                                     limb_attr):
    """
    Test if the limbs.direction and limbs.up_direction are properly updated after
    the recursive_delete_limb_guides function
    :param maya_scene:
    :type maya_scene:
    :param cog_limb:
    :type cog_limb: PymelLimb
    :param asset_controller:
    :type asset_controller: AssetController
    :param limb_attr:
    :type limb_attr: str
    :return:
    :rtype:
    """
    import pymel.core as pm

    pymel_limb_attr = pm.Attribute(f'{cog_limb}.{limb_attr}')

    original_value = pymel_limb_attr.get()
    asset_controller.recursive_delete_limb_guides(cog_limb)
    new_direction = pymel_limb_attr.get()

    assert new_direction == original_value, \
        f'Expected {limb_attr} {original_value} after delete limbs'\
        f' guide on limbs {cog_limb}, got: {new_direction}.'


def test_check_limb_direction_after_guide_delete(maya_scene, cog_limb,
                                                 asset_controller,
                                                 limb_attr='direction'):
    abstract_check_limb_direction_after_guide_delete(maya_scene, cog_limb,
                                                     asset_controller,
                                                     limb_attr)


def test_check_limb_up_direction_after_guide_delete(maya_scene, cog_limb,
                                                    asset_controller,
                                                    limb_attr='up_direction'):
    abstract_check_limb_direction_after_guide_delete(maya_scene, cog_limb,
                                                     asset_controller,
                                                     limb_attr)


def test_check_limb_length_after_guide_delete(maya_scene, cog_limb,
                                              asset_controller,
                                              limb_attr='length'):
    abstract_check_limb_direction_after_guide_delete(maya_scene, cog_limb,
                                                     asset_controller,
                                                     limb_attr)


def test_position_after_guide_rebuild(maya_scene, cog_limb, asset_controller):
    import pymel.core as pm

    guides = cog_limb.get_guides()
    stored_positions = [pm.xform(_, q=True, ws=True, t=True) for _ in guides]
    assert isinstance(asset_controller, AssetController), \
        f'asset_controller {asset_controller} is not an instance of the ' \
        f'AssetController class.'
    asset_controller.recursive_delete_limb_guides(cog_limb)
    asset_controller.recursive_build_limb_guides(cog_limb)
    rebuilt_cog_limb = cog_limb.root.get_children()[0]
    rebuilt_guides = rebuilt_cog_limb.get_guides()

    for rebuilt_guide, stored_position in zip(rebuilt_guides, stored_positions):
        current_position = pm.xform(rebuilt_guide, q=True, ws=True, t=True)
        assert current_position == stored_position, \
            f'Expected position {stored_position} after rebuild of guide ' \
            f'{rebuilt_guide}, got: {current_position}.'
