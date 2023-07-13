# Import necessary modules
import sys
import pytest

from PySide2 import QtCore, QtWidgets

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
    root_limb_model = asset_controller.create_asset(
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
def root_limb_model(asset_controller):
    _root_limb_model = asset_controller.root_pymel_limb
    assert str(_root_limb_model) == 'root_limb'
    print(f'_root_limb_pymel_limb: {_root_limb_model}')
    return _root_limb_model


@pytest.fixture(scope='function')
def root_limb(root_limb_model):
    """
    Initialize and root_limb from root_pymel_limb.
    :param root_limb_model:
    :type root_limb_model: MayaLimbModel
    :return: limb instance.
    :rtype: Limb
    """
    from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb import MayaLimb
    root_limb = MayaLimb(root_limb_model)
    return root_limb


def test_root_limb_type(maya_scene, root_limb):
    from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb import MayaLimb
    assert isinstance(root_limb, MayaLimb), f'Expected a root_limb of type ' \
                                            f'MayaLimb, got: {root_limb} of ' \
                                            f'type: {type(root_limb)}.'


def test_root_limb_pymel_limb_type(maya_scene, root_limb):
    from smks_core.rigging.pymonk.limbs.limb_models.maya_limb_model \
        import MayaLimbModel
    model = root_limb.model
    assert isinstance(model, MayaLimbModel), f'Expected a root_limb with a ' \
                                             f'model of type MayaLimbModel, ' \
                                             f'got: {model} of type ' \
                                             f'{type(model)}.'


def test_root_limb_root_property(maya_scene, root_limb, root_limb_model):
    model = root_limb.model
    assert model == root_limb_model, \
        f'Expected that root property return a MayaLimb instance, and that ' \
        f'its \'model\' property returns root_limb_model {root_limb_model}, ' \
        f'got: {model}.'


def test_naming_convention_property(maya_scene, root_limb_model):
    from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb import MayaLimb
    root_limb = MayaLimb(root_limb_model)
    assert isinstance(root_limb.naming_convention, NamingConvention), \
        f'Expected that root_limb\'s naming_convention property returns an ' \
        f'instance of type NamingConvention, got: ' \
        f'{type(root_limb.naming_convention)}.'
