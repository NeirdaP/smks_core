# Kabaret Tools
import os
import logging
from smks_studio.flow.common.dcc_scripts.maya.process.startup import _SESSION
from smks_core.pipe import attributes

SPACE = ' ' * 4


# task ------------------------------------------------------------------------
def get_current_task():
    """
    Return the current_task instance when in a maya scene open with Kabaret.
    """
    try:
        current_task = _SESSION.kabaret_context._mng.parent
        return current_task
    except Exception:
        raise


def get_maya_task_name(task):
    """
    Return a string of given Kabaret task's name.
    """
    return task.name()


def get_maya_task_path(task):
    """
    Return a string with filename
    """
    # return task._mng.__dict__.get('children').get('scene').path()
    return task.scene.path()


def get_path_basename_from_task(task):
    return task.scene.path_basename()


# asset -----------------------------------------------------------------------
def get_asset_from_task(task):
    """
    Return current asset from Maya Kabaret current_task.
    """
    asset = task._mng.parent
    logging.info('asset (maya): {}'.format(asset))
    return asset


def get_asset_from_flow_shad_anim(flow_shad_anim):
    """
    Return current asset from Kabaret flow_shad_anim instance.
    """
    asset = flow_shad_anim.asset
    logging.info('asset (hook): {}'.format(asset))
    return asset


def get_asset(flow_shad_anim=None):
    """
    Return current asset instance based on either current_task if inside of a
    maya task scene or from the optionnal flow_shad_anim argument.
    Note: flow_shad_anim is mandatory when outside Maya (e.g.: hook script)

    :param [flow_shad_anim]: flow_shad_anim instance, defaults to None
    :type [flow_shad_anim]: [FlowShadAnim] optional
    :return: Asset instance]
    :rtype: Asset
    """
    asset = None
    if flow_shad_anim is None:
        current_task = get_current_task()
        asset = get_asset_from_task(current_task)
    else:
        asset = get_asset_from_flow_shad_anim(flow_shad_anim)
    if asset is None:
        logging.info('Unable to get asset')

    return asset


def get_project_from_asset(asset):
    return asset._mng.parent._mng.parent._mng.parent._mng.parent


def get_project_mame_from_asset(asset):
    """
    :return: string of parent project related to given asset instance
    :rtype: str
    """
    return get_project_from_asset(asset).name()


def get_asset_name(asset):
    """
    Return a string of the given asset's name
    """
    # asset = get_asset(flow_shad_anim)
    logging.info('asset: {}'.format(asset))

    asset_name = asset.name()
    logging.info('asset_name: {}'.format(asset_name))
    return asset_name


def get_asset_type(asset):
    """
    Return the given asset's object type
    """
    asset_type = type(asset)
    logging.info('asset_type: {}'.format(asset_type))
    return asset_type


def get_asset_type_name(asset):
    """
    Return a string of the givent asset's type
    """
    asset_type_name = asset.asset_type_name()
    logging.info('asset_type_name: {}'.format(asset_type_name))
    return '{}S'.format(asset_type_name)


# VrayUserAttribute -----------------------------------------------------------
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


# BKSN ------------------------------------------------------------------------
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


# Paths -----------------------------------------------------------------------
def get_asset_sources_path_from_asset(asset):
    """
    Return given asset's sources path
    """
    # asset = get_asset()
    return asset.sources.path()


def get_asset_skin_export_path_from_task(task, skin_data_folder_name='skin'):
    """
    Return a path to export skin data related to:
    - the current asset (asset_type, asset_name)
    - the current task (setup)
    """
    task_name = get_maya_task_name(task)

    asset = get_asset_from_task(task)
    # asset_name = get_asset_name(asset)
    # asset_type_name = get_asset_type_name(asset)
    asset_sources_path = get_asset_sources_path_from_asset(asset)

    return os.path.join(asset_sources_path, task_name, skin_data_folder_name)


def get_item_skin_export_path_from_task(item, task, ext='xml'):
    logging.info('Getting item_skin_export_path_from_task...')
    asset_path = get_asset_skin_export_path_from_task(task)
    logging.info('{}asset_path: {}'.format(SPACE, asset_path))
    item_skin_export_path = None
    if item is None:
        item_skin_export_path = asset_path
    else:
        item_skin_export_path = os.path.join(asset_path, item)
    logging.info('item_skin_export_path: {}'.format(item_skin_export_path))
    return '.'.join([item_skin_export_path, ext])


def get_asset_path(asset):
    return asset.path()


def get_mod_path_from_asset(asset):
    return asset.mod.path()


def get_facial_path_from_asset(asset):
    return asset.fx_setup.facial.path()
