import logging
from smks_studio.flow.common.dcc_scripts.maya.process.startup import _SESSION
from smks_core.pipe import attributes

SPACE = ' ' * 4


# Kabaret related functions
def get_asset_from_hook(flow_shad_anim):
    """
    Return current asset from Kabaret flow_shad_anim instance.
    Requires Kabaret
    """
    asset = flow_shad_anim.asset
    logging.info('asset (hook): {}'.format(asset))
    return asset


def get_maya_task():
    # script editor/maya tools
    try:
        current_task = _SESSION.kabaret_context._mng.parent
        return current_task
    except Exception:
        raise


def get_asset_from_maya():
    """Return current asset from Maya Kabaret current_task. Requires Kabaret"""
    current_task = get_maya_task()
    manager = current_task._mng
    asset = manager.parent
    logging.info('asset (maya): {}'.format(asset))
    return asset


def get_asset(flow_shad_anim=None):
    asset = None
    if flow_shad_anim is None:
        asset = get_asset_from_maya()
    else:
        asset = get_asset_from_hook(flow_shad_anim)
    if asset is None:
        logging.info('Unable to get asset')

    return asset


def get_asset_name(asset):
    # asset = get_asset(flow_shad_anim)
    logging.info('asset: {}'.format(asset))

    asset_name = asset.name()
    logging.info('asset_name: {}'.format(asset_name))
    return asset_name


def get_asset_type(asset):
    asset_type = type(asset)
    logging.info('asset_type: {}'.format(asset_type))
    return asset_type


def get_asset_type_name(asset):
    asset_type_name = asset.asset_type_name()
    logging.info('asset_type_name: {}'.format(asset_type_name))
    return asset_type_name


# VrayUserAttribute
def update_vray_attr_from_asset(asset, item):
    """
    Update or Add Vray user attribute on every member of the <ASSET>_BKSN with
    value:
    'ASSETNAME={asset_name}', 'TYPENAME={asset_type}', '{asset_name}=sel'
    """
    logging.info('Updating vrayUserAttr on {}...'.format(item))
    # asset_name = path_tools.get_scene_info('asset').split('=')[-1]
    asset_name = get_asset_name(asset)
    # asset_type = path_tools.get_scene_info('asset_type').split('=')[-1]
    asset_type_name = get_asset_type_name(asset)
    logging.info('asset_type_name: {}'.format(asset_type_name))
    attributes.update_vray_attr(
        item, asset_name=asset_name, asset_type=asset_type_name)


# BKSN
def get_bksn_name(asset):
    """Return BKSN Name."""
    # get asset$
    logging.debug('Getting bksn_name from scene info...')
    # asset = path_tools.get_scene_info('asset')
    asset_name = get_asset_name(asset)
    logging.debug('{}asset_name: {}'.format(SPACE, asset_name))

    bksn_name = '_'.join((asset_name, 'BKSN'))
    logging.debug('{}bksn_name: {}'.format(SPACE, bksn_name))
    return bksn_name


def get_static_bksn_name(asset):
    """Return STATIC BKSN Name."""
    # get asset$
    logging.debug('Getting bksn_name from scene info...')
    # asset = path_tools.get_scene_info('asset')
    asset_name = get_asset_name(asset)
    logging.debug('{}asset_name: {}'.format(SPACE, asset_name))

    bksn_name = '_'.join((asset_name, 'BKSN', 'STATIC'))
    logging.debug('{}bksn_name: {}'.format(SPACE, bksn_name))
    return bksn_name
