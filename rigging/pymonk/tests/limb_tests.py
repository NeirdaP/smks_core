import pymel.core as pm
from smks_core.rigging.pymonk.limbs import LimbController
from smks_core.rigging.pymonk.limbs._abstract_limbs import AbstractLimb


def get_root_limb_return():
    root_limb = LimbController.get_limb(
        'root', limb_side='center', pymel_limb=None, asset_name='TestRoot')
    try:
        if not isinstance(root_limb, AbstractLimb):
            raise TypeError(
                'Expected a root_limb of type {}, got {}'.format(
                    AbstractLimb, type(root_limb)))
    except Exception as e:
        raise e
    finally:
        root_pymel_limb = root_limb.pymel_limb
        print('Deleting root_pymel_limb {}...'.format(root_pymel_limb))
        pm.delete(root_pymel_limb)


def root_limb_side():
    expected_side = 'center'
    root_limb = LimbController.get_limb(
        'root', limb_side=expected_side, pymel_limb=None, asset_name='TestRoot')
    print('limb_instance.side: {}'.format(root_limb.side))
    try:
        if root_limb.side != expected_side:
            raise ValueError('Expected side {}, got {}'.format(
                expected_side, root_limb.side))
    except Exception as e:
        raise e
    finally:
        root_pymel_limb = root_limb.pymel_limb
        print('Deleting root_pymel_limb {}...'.format(root_pymel_limb))
        pm.delete(root_pymel_limb)


def root_limb_naming_convention():
    expected_side = 'center'
    root_limb = LimbController.get_limb(
        'root', limb_side=expected_side, pymel_limb=None,
        asset_name='TestRoot')
    print('limb_instance.side: {}'.format(root_limb.side))

    try:
        if root_limb.naming_convention_name != 'Supamonks':
            raise ValueError('Expected side {}, got {}'.format(
                expected_side, root_limb.side))
    except Exception as e:
        raise e
    finally:
        root_pymel_limb = root_limb.pymel_limb
        print('Deleting root_pymel_limb {}...'.format(root_pymel_limb))
        pm.delete(root_pymel_limb)

    # print('limb_instance.name: {}'.format(limb_instance.name))
