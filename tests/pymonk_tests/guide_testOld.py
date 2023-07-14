# Import necessary modules
import sys
import pytest

from PySide2 import QtCore, QtWidgets

from smks_core.rigging.pymonk.limbs.settings import LimbSettingsManager

smks_core_path = r'C:\system\profiles\simonk\Documents\_script\smks'
if smks_core_path not in sys.path:
    sys.path.append(smks_core_path)

from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME
from smks_core.rigging.pymonk.assets.asset_controller import AssetController

if __name__ == '__main__':
    QtCore.QCoreApplication.setAttribute(QtCore.Qt.AA_ShareOpenGLContexts)
    qt_app = QtWidgets.QApplication(sys.argv)

import maya.standalone
maya.standalone.initialize()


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


def test_root_guide0_name(maya_scene):
    asset_controller = AssetController()
    root_limb = asset_controller.root_pymel_limb
    root_guides = root_limb.get_guides()
    exp_name = 'position_guide'
    assert str(root_guides[0]) == exp_name, \
        f'expected root_guide[0] named : \'{exp_name}\', ' \
        f'got: \'{root_guides[0]}\'.'


def test_root_guide1_name(maya_scene):
    asset_controller = AssetController()
    root_limb = asset_controller.root_pymel_limb
    root_guides = root_limb.get_guides()
    exp_name = 'traj_guide'
    assert str(root_guides[1]) == exp_name, \
        f'expected root_guide[1] named : \'{exp_name}\', ' \
        f'got: \'{root_guides[1]}\'.'


def test_root_guide2_name(maya_scene):
    asset_controller = AssetController()
    root_limb = asset_controller.root_pymel_limb
    root_guides = root_limb.get_guides()
    exp_name = 'fly_guide'
    assert str(root_guides[2]) == exp_name, \
        f'expected root_guide[2] named : \'{exp_name}\', ' \
        f'got: \'{root_guides[2]}\'.'


def test_root_has_children(maya_scene):
    asset_controller = AssetController()
    root_limb = asset_controller.root_pymel_limb
    assert root_limb.get_children()


def test_child_type_is_cog(maya_scene):
    asset_controller = AssetController()
    root_limb = asset_controller.root_pymel_limb
    for child in root_limb.get_children():
        assert child.otherType.get() == 'cog'


def test_cog_guide0_name():
    asset_controller = AssetController()
    root_limb = asset_controller.root_pymel_limb
    cog_limb = root_limb.get_children()[0]
    assert str(cog_limb.get_guides()[0]) == 'cog_guide'


def test_cog_guide1_name():
    asset_controller = AssetController()
    root_limb = asset_controller.root_pymel_limb
    cog_limb = root_limb.get_children()[0]
    assert str(cog_limb.get_guides()[1]) == 'cog_tip_guide'


def test_cog_guide2_name():
    asset_controller = AssetController()
    root_limb = asset_controller.root_pymel_limb
    cog_limb = root_limb.get_children()[0]
    assert str(cog_limb.get_guides()[2]) == 'cog_up_guide'


def test_rebuild_guide():
    import pymel.core as pm
    asset_controller = AssetController()
    root_limb = asset_controller.root_pymel_limb
    cog_limb = root_limb.get_children()[0]
    guides = cog_limb.get_guides()
    stored_positions = [pm.xform(_, q=True, ws=True, t=True) for _ in guides]

    asset_controller.recursive_delete_limb_guides(root_limb)
    asset_controller.recursive_build_limb_guides(root_limb)
    cog_limb = root_limb.get_children()[0]
    guides = cog_limb.get_guides()
    for guide, stored_position in zip(guides, stored_positions):
        current_position = pm.xform(guide, q=True, ws=True, t=True)
        assert current_position == stored_position
        