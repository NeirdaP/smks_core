import pytest
import maya.standalone
maya.standalone.initialize()

from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME
from smks_core.rigging.pymonk.asset_controller import AssetController
from smks_core.rigging.pymonk.asset_structures.biped import Biped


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
    import pymel.core as pm
    asset_controller.apply_preset(Biped.dict)
    root_limb = asset_controller.root_pymel_limb
    asset_controller.recursive_mirror_limbs(root_limb)
    asset_controller.recursive_build_limb_guides(root_limb)
    pm.select('l_sole_2_guide', r=True)
    pm.move(1.5, 0, 0, r=True, os=True, wd=True)
    pm.select('l_sole_3_guide', r=True)
    pm.move(-1.5, 0, 0, r=True, os=True, wd=True)
    asset_controller.recursive_mirror_limb_guides(root_limb)
    asset_controller.recursive_build_limb_mod(root_limb)
    asset_controller.recursive_build_limb_rig(root_limb)
    l_eye_limb = asset_controller.get_pymel_limbs_of_type('eye', side='left',
                                                          increment=None)
    l_eye_controllers = l_eye_limb.get_anims()
    assert l_eye_controllers, f'Expected anim controllers for left eye, got: ' \
                              f'{l_eye_controllers}'
