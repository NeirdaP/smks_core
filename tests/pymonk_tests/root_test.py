# Import necessary modules
import sys
import pytest

from PySide2 import QtCore, QtWidgets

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
    asset_controller.create_asset(
        asset_name='TestAsset',
        naming_convention_name=DEFAULT_NAMING_CONVENTION_NAME)

    yield

    # Clean up the scene after the tests
    cmds.file(new=True, force=True)


def test_root_limb_exists(maya_scene):
    import maya.cmds as cmds
    # Check if the cube exists in the scene
    assert cmds.objExists('root_limb'), 'root_limb does not exist in the Maya' \
                                        ' scene'


def test_root_limb_other_type(maya_scene):
    import pymel.core as pm
    root_limb = pm.PyNode('root_limb')
    valid_type = 'root'
    # Check if the sphere exists in the scene
    assert root_limb.otherType.get() == valid_type, f'root_limb is not of type'\
                                                    f': \'{valid_type}\'.'
