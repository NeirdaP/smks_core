# Import necessary modules
import sys
import pytest

from PySide2 import QtCore, QtWidgets
from smks_core.logging import LOGGER


smks_core_path = r'C:\system\profiles\simonk\Documents\_script\smks'
if smks_core_path not in sys.path:
    sys.path.append(smks_core_path)

from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME, \
    NamingConvention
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
def root_limb_pymel_limb(asset_controller):
    _root_limb_pymel_limb = asset_controller.root_pymel_limb
    assert str(_root_limb_pymel_limb) == 'root_limb'
    print(f'_root_limb_pymel_limb: {_root_limb_pymel_limb}')
    return _root_limb_pymel_limb


@pytest.fixture(scope='function')
def root_limb(root_limb_pymel_limb):
    """
    Initialize and root_limb from root_pymel_limb.
    :param root_limb_pymel_limb:
    :type root_limb_pymel_limb: PymelLimb
    :return: limb instance.
    :rtype: Limb
    """
    from smks_core.rigging.pymonk.limbs.limb import Limb
    root_limb = Limb(root_limb_pymel_limb)

    return root_limb


def test_root_limb_type(maya_scene, root_limb):
    from smks_core.rigging.pymonk.limbs.limb import Limb
    assert isinstance(root_limb, Limb), f'Expected a root_limb of type Limb, ' \
                                        f'got: {type(root_limb)}'


def test_root_limb_pymel_limb_type(maya_scene, root_limb):
    from smks_core.rigging.pymonk.limbs.pymel_limbs.pymel_limb import PymelLimb
    assert isinstance(root_limb.pymel_limb, PymelLimb), \
        f'Expected a root_limb with a pymel_limb, got: {root_limb.pymel_limb}.'


def test_root_limb_root_property(maya_scene, root_limb):
    LOGGER.info(f'root_limb: {root_limb} (type: {type(root_limb)})')
    LOGGER.info(f'root_limb.root: {root_limb.root} (type: '
                f'{type(root_limb.root)})')
    LOGGER.info(f'root_limb.root.pymel_limb: {root_limb.root.pymel_limb} (type: '
                f'{type(root_limb.root.pymel_limb)})')
    LOGGER.info(f'root_limb_pymel_limb: {root_limb_pymel_limb} (type: '
                f'{type(root_limb_pymel_limb)})')
    assert root_limb.root.pymel_limb == root_limb_pymel_limb


def test_naming_convention_property(maya_scene, root_limb_pymel_limb):
    from smks_core.rigging.pymonk.limbs.limb import Limb
    root_limb = Limb(root_limb_pymel_limb)
    assert isinstance(root_limb.naming_convention, NamingConvention)
