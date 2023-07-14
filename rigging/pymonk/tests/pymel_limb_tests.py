import pymel.core as pm

from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME
from smks_core.rigging.pymonk.assets.asset_controller import AssetController
from smks_core.rigging.pymonk.limbs.settings import LimbSettingsManager

from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_controller import PymelLimbController
from smks_core.rigging.pymonk.limbs.limb_models.maya_limb_model \
    import MayaLimbModel
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_exceptions import ExistingRootError

TEST_ASSET_NAME = 'Test_asset_name'


def get_asset_root_return():
    """
    get_limb_loc_return
    :return:
    :rtype:
    """
    pymel_limb_controller = PymelLimbController()
    root_pymel_limb = \
        pymel_limb_controller.asset_controller.get_initialized_pymel_limb(
        PymonkEnum.ROOT, asset_name=TEST_ASSET_NAME)
    if not root_pymel_limb:
        raise RuntimeError(
            'Nothing was returned from LimbController.get_limb_loc')
    message = (
        '{} (type: {}) was successfully returned'.format(
            root_pymel_limb, type(root_pymel_limb))
    )
    pm.delete(root_pymel_limb)
    return message


def root_is_unique():
    """
    Test that only one asset_root can be created in the scene
    :return:
    :rtype:
    """
    message = 'no message yet'
    root_pymel_limbs = []
    try:
        for i in range(2):
            pymel_limb_controller = PymelLimbController()
            root_pymel_limbs.append(pymel_limb_controller.get_initialized_pymel_limb(
                PymonkEnum.ROOT, asset_name=TEST_ASSET_NAME))
    except ExistingRootError as e:
        print(e)
        message = 'The proper exception has been raised'
        return message
    finally:
        print('Deleting {} root_pymel_limbs...'.format(len(root_pymel_limbs)))
        pm.delete(root_pymel_limbs)


def root_has_increment():
    pymel_limb_controller = PymelLimbController()
    root_pymel_limb = pymel_limb_controller.get_initialized_pymel_limb(
        PymonkEnum.ROOT, asset_name=TEST_ASSET_NAME)
    value = root_pymel_limb.increment.get()
    if not value > -1:
        raise ValueError('Expected increment value, got {}'.format(value))
    if not isinstance(value, int):
        raise TypeError('Expected increment of type int, got {}'.format(type(
            value)))
    pm.delete(root_pymel_limb)


def delete_pymel_limb(pymel_limb):
    """
    cleanup function to run in the finally block
    :param pymel_limb: PymelLimb instance
    :type pymel_limb: MayaLimbModel
    :return:
    :rtype:
    """
    print('Deleting pymel_limbs {}...'.format(pymel_limb))
    pm.delete(pymel_limb)


def get_root_limb_return():
    pymel_limb_controller = PymelLimbController()
    root_pymel_limb = pymel_limb_controller.get_initialized_pymel_limb(
        PymonkEnum.ROOT,
        limb_side=PymonkEnum.CENTER,
        pymel_limb=None,
        asset_name=TEST_ASSET_NAME
    )
    try:
        if not isinstance(root_pymel_limb, MayaLimbModel):
            raise TypeError(
                'Expected a root_limb of type {}, got {}'.format(
                    MayaLimbModel, type(root_pymel_limb)))
    except Exception as e:
        raise e
    finally:
        delete_pymel_limb(root_pymel_limb)


def root_limb_side():
    expected_side = PymonkEnum.CENTER
    pymel_limb_controller = PymelLimbController()
    root_pymel_limb = pymel_limb_controller.get_initialized_pymel_limb(
        PymonkEnum.ROOT, limb_side=expected_side, pymel_limb=None,
        asset_name=TEST_ASSET_NAME)
    side = root_pymel_limb.get_side_name()
    print('side: {}'.format(side))
    try:
        if side != expected_side:
            raise ValueError('Expected side {}, got {}'.format(
                expected_side, side))
    except Exception as e:
        raise e
    finally:
        delete_pymel_limb(root_pymel_limb)


def root_limb_naming_convention():
    expected_convention = DEFAULT_NAMING_CONVENTION_NAME
    pymel_limb_controller = PymelLimbController()
    root_pymel_limb = pymel_limb_controller.get_initialized_pymel_limb(
        limb_type=PymonkEnum.ROOT,
        limb_side=PymonkEnum.CENTER,
        pymel_limb=None,
        asset_name=TEST_ASSET_NAME)
    naming_convention_name = root_pymel_limb.naming_convention_name.get()
    print('naming_convention_name: {}'.format(naming_convention_name))

    try:
        if naming_convention_name != expected_convention:
            raise ValueError(
                'Expected naming_convention_name {}, got: {}.'.format(
                    expected_convention, naming_convention_name))
    except Exception as e:
        raise e
    finally:
        delete_pymel_limb(root_pymel_limb)

    # print('limb_instance.name: {}'.format(limb_instance.name))


def get_all_nodes():
    prior_nodes = pm.ls()
    print(f'prior_nodes ({len(prior_nodes)})')
    prior_nodes_set = set(prior_nodes)
    print(f'prior_nodes_set ({len(prior_nodes_set)})')
    if len(prior_nodes) != len(prior_nodes_set):
        raise RuntimeError(f'Expected the same amount of prior_nodes ('
                           f'{prior_nodes}) and prior_nodes_set '
                           f'({prior_nodes_set})')
    return prior_nodes_set


def test_pymel_limb_delete_guides(test_type='spine'):
    # Create AssetController instance
    asset_controller = AssetController()
    # Create new test asset
    asset_controller.create_asset('Test Asset', 'Supamonks')

    # Create PymelLimb
    limb_settings = LimbSettingsManager.get_from_name(test_type)
    pymel_limb = asset_controller.add_child_limb_of_type(
        asset_controller.root_pymel_limb, limb_settings, position=None, side=None)

    prior_nodes = get_all_nodes()
    asset_controller.recursive_build_limb_guides(asset_controller.root_pymel_limb)

    guide_nodes = get_all_nodes()

    asset_controller.recursive_delete_limb_guides(asset_controller.root_pymel_limb)

    test_nodes = get_all_nodes()

    if len(test_nodes) > len(prior_nodes):
        leftover_nodes = test_nodes.difference(prior_nodes)
        pm.sets(leftover_nodes, n='leftover_nodes_set')
        raise RuntimeError(f'{len(leftover_nodes)} leftover_nodes are still '
                           f'in the scene.')
