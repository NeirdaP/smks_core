# Import necessary modules
import pytest

from smks_core.rigging.pymonk.limbs.settings.limb_settings import LimbSettings

import maya.standalone

from supa.lib.py_tools.features.pymonk.controller.pymonk_base_controller import \
    PymonkBaseController

maya.standalone.initialize()


@pytest.fixture(scope='session')
def maya_scene():
    import maya.cmds as cmds
    from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME
    # from smks_core.rigging.pymonk.assets.asset_controller import AssetController
    from smks_core.rigging.pymonk.assets.asset import Asset

    # Create a new Maya scene
    cmds.file(new=True, force=True)

    # Set up the scene with some objects --------------------------------------

    # asset_controller = PymonkBaseController()
    # root_limb_model = asset_controller.create_asset(
    #     asset_name='TestAsset',
    #     naming_convention_name=DEFAULT_NAMING_CONVENTION_NAME)

    asset = Asset('TestAsset',
                  naming_convention_name=DEFAULT_NAMING_CONVENTION_NAME)
    # -------------------------------------------------------------------------

    yield

    # Clean up the scene after the tests
    cmds.file(new=True, force=True)


@pytest.fixture(scope='function')
def asset_controller():
    from smks_core.rigging.pymonk.assets.asset_controller import AssetController
    _asset_controller = AssetController()

    return _asset_controller


@pytest.fixture(scope='function')
def root_limb_model(asset_controller):
    return asset_controller.root_limb_model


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


@pytest.fixture(scope='function')
def spine_limb_settings(root_limb_model):
    """
    Initialize and root_limb from root_pymel_limb.
    :param root_limb_model:
    :type root_limb_model: MayaLimbModel
    :return: limb instance.
    :rtype: Limb
    """
    from smks_core.rigging.pymonk.limbs.settings.body_limbs import Spine
    return Spine()


def test_asset_controller_type(maya_scene, asset_controller):
    from smks_core.rigging.pymonk.assets.asset_controller import AssetController
    assert isinstance(asset_controller, AssetController), \
        f'Expected an asset_controller of type AssetController, got: ' \
        f'{asset_controller} of type: {type(asset_controller)}.'


def test_root_limb_type(maya_scene, root_limb):
    from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb import MayaLimb
    assert isinstance(root_limb, MayaLimb), f'Expected a root_limb of type ' \
                                            f'MayaLimb, got: {root_limb} of ' \
                                            f'type: {type(root_limb)}.'


def test_root_limb_model_name(maya_scene, root_limb_model):
    assert root_limb_model == 'root_limb', f'Expected that root_limb_model be '\
                                           f'named \'root_limb\', got: ' \
                                           f'{root_limb_model}, (type: ' \
                                           f'{type(root_limb_model)}).'


def test_root_limb_model_type(maya_scene, root_limb):
    from smks_core.rigging.pymonk.limbs.limb_models.maya_limb_model \
        import MayaLimbModel
    model = root_limb.model
    assert isinstance(model, MayaLimbModel), f'Expected a root_limb with a ' \
                                             f'model of type MayaLimbModel, ' \
                                             f'got: {model} of type ' \
                                             f'{type(model)}.'


def test_root_limb_root_property(maya_scene, root_limb, root_limb_model):
    model = root_limb.model
    assert model == root_limb_model, f'Expected that root_limb.model returns ' \
                                     f'root_limb_model: {root_limb_model}, ' \
                                     f'got: {model} (type: {type(model)}).'


def test_naming_convention_property(maya_scene, root_limb_model):
    from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb import MayaLimb
    from smks_core.naming_conventions import NamingConvention
    root_limb = MayaLimb(root_limb_model)
    assert isinstance(root_limb.naming_convention, NamingConvention), \
        f'Expected that root_limb\'s naming_convention property returns an ' \
        f'instance of type NamingConvention, got: {type(root_limb.naming_convention)}.'


def test_spine_limb_settings(maya_scene, spine_limb_settings):
    assert isinstance(spine_limb_settings, LimbSettings), \
        f'Expected spine_limb_settings of type LimbSettings, got: ' \
        f'{spine_limb_settings} of type: {type(spine_limb_settings)}.'


def test_child_limb(maya_scene, root_limb, spine_limb_settings):
    root_limb.add_child_of_type(spine_limb_settings)
    children = root_limb.children
    assert children, f'Expected children, got: {children}'


def test_children_amount(maya_scene, root_limb, spine_limb_settings):
    root_limb.add_child_of_type(spine_limb_settings)
    children = root_limb.children
    amount = len(children)
    assert amount == 1, f'Expected 1 child, got {amount} children ({children}).'


def test_child_limb_type(maya_scene, root_limb, spine_limb_settings):
    from smks_core.rigging.pymonk.limbs.settings.body_limbs import Spine
    root_limb.add_child_of_type(spine_limb_settings)
    child = root_limb.children[0]
    assert isinstance(child, Spine), f'Expected Spine, got: {child} of type: ' \
                                     f'{type(child)}'
