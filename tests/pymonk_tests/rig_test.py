import pytest
import maya.standalone
maya.standalone.initialize()

from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME
from smks_core.rigging.pymonk.assets.asset_controller import AssetController
from smks_core.rigging.pymonk.assets.asset_structures import Biped


@pytest.fixture(scope='session')
def maya_scene():
    """
    Create a 'TestAsset' and apply 'Biped' asset structure to it.
    :return:
    :rtype:
    """
    import maya.cmds as cmds

    # Create a new Maya scene
    cmds.file(new=True, force=True)

    # Set up the scene with some objects
    asset_controller = AssetController()
    root_limb = asset_controller.create_asset(
        asset_name='TestAsset',
        naming_convention_name=DEFAULT_NAMING_CONVENTION_NAME)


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


def test_apply_biped_asset_structure(maya_scene, asset_controller):
    asset_controller.apply_preset(Biped.dict)


def test_biped_rig_build(maya_scene, asset_controller):
    asset_controller.apply_preset(Biped.dict)
    root_limb = asset_controller.root_pymel_limb
    asset_controller.recursive_mirror_limbs(root_limb)
    asset_controller.recursive_build_limb_guides(root_limb)
    asset_controller.recursive_mirror_limb_guides(root_limb)
    asset_controller.recursive_build_limb_mod(root_limb)
    asset_controller.recursive_build_limb_rig(root_limb)
    l_eye_limb = asset_controller.get_pymel_limbs_of_type('eye', side='left',
                                                          increment=None)
    l_eye_controllers = l_eye_limb.get_anims()
    assert l_eye_controllers, f'Expected anim controllers for left eye, got: ' \
                              f'{l_eye_controllers}'


def test_biped_rig_rebuild(maya_scene, asset_controller):
    asset_controller.apply_preset(Biped.dict)
    root_limb = asset_controller.root_pymel_limb
    asset_controller.recursive_mirror_limbs(root_limb)
    asset_controller.recursive_build_limb_guides(root_limb)
    asset_controller.recursive_mirror_limb_guides(root_limb)
    asset_controller.recursive_build_limb_mod(root_limb)
    asset_controller.recursive_build_limb_rig(root_limb)
    l_eye_limb = asset_controller.get_pymel_limbs_of_type('eye', side='left',
                                                          increment=None)
    amount_before = len(l_eye_limb.listAttr())
    asset_controller.recursive_delete_limb_rig(root_limb)
    asset_controller.recursive_build_limb_mod(root_limb)
    asset_controller.recursive_build_limb_rig(root_limb)
    amount_after = len(l_eye_limb.listAttr())

    assert amount_before == amount_after, f'Expected as many attributes before'\
                                          f' and after rebuild, got ' \
                                          f'respectively {amount_before} and ' \
                                          f'{amount_after}.'
