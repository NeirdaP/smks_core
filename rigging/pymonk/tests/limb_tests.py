import pymel.core as pm
from smks_core.rigging.pymonk.limbs import LimbController
from smks_core.rigging.pymonk.limbs.base_limb import BaseLimb
from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME

TEST_ROOT = 'test_root'


def delete_pymel_limb(limb):
    """
    cleanup function to run in the finally block
    :param limb:
    :type limb:
    :return:
    :rtype:
    """
    print('Deleting limb: {}...'.format(limb))
    pymel_limb = limb.pymel_limb
    print('Deleting pymel_limb {}...'.format(pymel_limb))
    pm.delete(pymel_limb)


def get_root_limb_return():
    root_limb = LimbController.get_limb(
        PymonkEnum.ROOT,
        limb_side=PymonkEnum.CENTER,
        pymel_limb=None,
        asset_name=TEST_ROOT
    )
    try:
        if not isinstance(root_limb, BaseLimb):
            raise TypeError(
                'Expected a root_limb of type {}, got {}'.format(
                    BaseLimb, type(root_limb)))
    except Exception as e:
        raise e
    finally:
        delete_pymel_limb(root_limb)


def root_limb_side():
    expected_side = PymonkEnum.CENTER
    root_limb = LimbController.get_limb(
        PymonkEnum.ROOT, limb_side=expected_side, pymel_limb=None,
        asset_name=TEST_ROOT)
    print('limb_instance.side: {}'.format(root_limb.side))
    try:
        if root_limb.side != expected_side:
            raise ValueError('Expected side {}, got {}'.format(
                expected_side, root_limb.side))
    except Exception as e:
        raise e
    finally:
        delete_pymel_limb(root_limb)


def root_limb_naming_convention():
    expected_convention = DEFAULT_NAMING_CONVENTION_NAME
    root_limb = LimbController.get_limb(
        limb_type=PymonkEnum.ROOT,
        limb_side=PymonkEnum.CENTER,
        pymel_limb=None,
        asset_name=TEST_ROOT)
    print('limb_instance.naming_convention_name: {}'.format(root_limb.naming_convention_name))

    try:
        if root_limb.naming_convention_name != expected_convention:
            raise ValueError(
                'Expected naming_convention_name {}, got: {}.'.format(
                    expected_convention, root_limb.naming_convention_name))
    except Exception as e:
        raise e
    finally:
        delete_pymel_limb(root_limb)

    # print('limb_instance.name: {}'.format(limb_instance.name))
