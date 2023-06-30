# Import necessary modules
import sys
import pytest

from PySide2 import QtCore, QtWidgets

from smks_core.rigging.pymonk.limbs.limb import Limb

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

def test_limb(maya_scene, root_limb):
    Limb(root_limb)

