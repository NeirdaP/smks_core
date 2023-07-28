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

    yield

    # Clean up the scene after the tests
    cmds.file(new=True, force=True)


def test_child_limb_other_type(maya_scene):
    valid_type = 'spine'
    child_limb_settings = LimbSettingsManager.get_from_name(valid_type)
    asset_controller = AssetController()
    root_limb = asset_controller.root_limb_model
    child_limb = asset_controller.add_child_limb_of_type(root_limb,
                                                         child_limb_settings)
    assert child_limb.otherType.get() == valid_type, f'child_limb is not of ' \
                                                     f'type: \'{valid_type}\'.'


def test_child_limb_parent(maya_scene):
    valid_type = 'spine'
    asset_controller = AssetController()
    root_limb = asset_controller.root_limb_model
    child_limb_settings = LimbSettingsManager.get_from_name(valid_type)
    child_limb = asset_controller.add_child_limb_of_type(root_limb,
                                                         child_limb_settings)
    parent = child_limb.get_parent()
    assert parent == root_limb, f'expected {root_limb} as child_limb\' parent,'\
                                f' got:  {parent}.'
