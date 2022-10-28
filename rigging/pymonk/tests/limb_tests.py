from ..limbs import LimbController
import pymel.core as pm


def get_asset_root_return():
    """
    get_limb_loc_return
    :return:
    :rtype:
    """

    asset_root = LimbController.get_limb_loc('root')
    if not asset_root:
        raise RuntimeError(
            'Nothing was returned from LimbController.get_limb_loc')
    message = (
        '{} (type: {}) was successfully returned'.format(
            asset_root, type(asset_root))
    )
    return message


def root_is_unique():
    """
    Test that only one asset_root can be created in the scene
    :return:
    :rtype:
    """
    asset_root1 = LimbController.get_limb_loc('root')
    asset_root2 = LimbController.get_limb_loc('root')
    if pm.objExists(asset_root2):
        raise RuntimeError('asset_root2 {} should not exist after {}.'.format(
            asset_root2, asset_root1))
