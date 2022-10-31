from ..limbs.maya_limb import PymelLimbController
from smks_core.rigging.pymonk.limbs.maya_limb.pymel_limb_exceptions \
    import ExistingRootError
import pymel.core as pm


def get_asset_root_return():
    """
    get_limb_loc_return
    :return:
    :rtype:
    """

    root_pymel_limb = PymelLimbController.get_pymel_limb('root')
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
            root_pymel_limbs.append(PymelLimbController.get_pymel_limb('root'))
    except ExistingRootError as e:
        print(e)
        message = 'The proper exception has been raised'
        return message
    finally:
        print('Deleting {} root_pymel_limbs...'.format(len(root_pymel_limbs)))
        pm.delete(root_pymel_limbs)


def root_has_increment():
    root_pymel_limb = PymelLimbController.get_pymel_limb('root')
    value = root_pymel_limb.increment.get()
    if not value > -1:
        raise ValueError('Expected increment value, got {}'.format(value))
    if not isinstance(value, int):
        raise TypeError('Expected increment of type int, got {}'.format(type(
            value)))
    pm.delete(root_pymel_limb)
