# Kabaret Tools
import os
import glob
import logging
from smks_studio.flow.common.dcc_scripts.maya.process.startup import _SESSION
# from smks_studio.flow.organ.project.bank.asset import Asset
from smks_core.utils.maya import attributes as maya_attributes
from smks_core.pipe import attributes as pipe_attributes
from smks_core.rigging import lib
from smks_core.utils.maya import pymel_tools

SPACE = ' ' * 4
SKIN_DATA_EXT = str(lib.SKIN_DATA_EXT)


#  _____         _
# |_   _|_ _ ___| | __
#   | |/ _` / __| |/ /
#   | | (_| \__ \   <
#   |_|\__,_|___/_|\_\
def get_current_task():
    """
    Return the current_task instance when in a maya scene open with Kabaret.
    """
    try:
        current_task = _SESSION.kabaret_context._mng.parent
        return current_task
    except Exception:
        raise


def get_maya_task_name(task, degree=0):
    """
    Return a string of given Kabaret task's name.
    """
    # return task._mng.parent.name()
    return task.name()


def get_maya_task_path(task):
    """
    Return a string with filename
    """
    # return task._mng.__dict__.get('children').get('scene').path()
    return task.scene.path()


def get_path_basename_from_task(task):
    return task.scene.path_basename()


def find_attr_in_flow(kabaret_object, attribute_name):
    """
    .. codeauthor:: Steeve VINCENT <https://gitlab.com/firegreen>
    Check all parents to find an attribute corresponding to attribute_name
    :param kabaret_object: object from which we check parents
    :param attribute_name: the name of attribute to find
    :return: the corresponding attribute if it exists, None otherwise
    """

    while kabaret_object:
        try:
            return getattr(kabaret_object, attribute_name)
        except AttributeError:
            parent = kabaret_object._mng.parent
            return find_attr_in_flow(parent, attribute_name)
        return None


#     _                 _
#    / \   ___ ___  ___| |_
#   / _ \ / __/ __|/ _ \ __|
#  / ___ \\__ \__ \  __/ |_
# /_/   \_\___/___/\___|\__|
def get_asset_from_task(task):
    """
    Return current asset from Maya Kabaret current_task.
    """
    logging.info('Getting Asset instance from task ({}): {}'.format(
        task.name(), task))
    logging.info('task_asset: {}'.format(task.asset))
    asset = find_attr_in_flow(task, 'asset')
    logging.info('find_attr_in_parents(task, \'asset\'): {}'.format(asset))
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
        logging.info('asset: {}'.format(asset))
    else:
        asset = get_asset_from_flow_shad_anim(flow_shad_anim)
    if asset is None:
        raise RuntimeError('Unable to get asset')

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


# __     __               _   _                _   _   _
# \ \   / / __ __ _ _   _| | | |___  ___ _ __ / \ | |_| |_ _ __
#  \ \ / / '__/ _` | | | | | | / __|/ _ \ '__/ _ \| __| __| '__|
#   \ V /| | | (_| | |_| | |_| \__ \  __/ | / ___ \ |_| |_| |
#    \_/ |_|  \__,_|\__, |\___/|___/\___|_|/_/   \_\__|\__|_|
#                   |___/
def compute_vray_attr_value(asset):
    """
    :return: asset's vrayUserAttribute value
    :rtype: str
    """
    # values = [
    #     'ASSETNAME={}'.format(asset_name),
    #     'TYPENAME={}'.format(asset_type),
    #     '{}=sel'.format(asset_name),
    # ]
    # logging.debug('values: {}'.format(values))
    # return ';'.join(values)
    return asset.get_vray_user_attributes_str()


def update_vray_attr(item, asset):
    """
    Update given item's vrayUserAttribute value
    :return: item's Vray Attribute.
    :rtype: None
    """
    # Get  attr full name
    vray_user_attr = pipe_attributes.get_item_vray_user_attr_name(item)

    # Update
    logging.info("Updating vray_user_attr: '{}'...".format(vray_user_attr))
    value = compute_vray_attr_value(asset)
    logging.info('value: {}'.format(value))
    maya_attributes.update_attr(vray_user_attr, value)
    return vray_user_attr


def update_item_vray_attr_from_asset(item, asset):
    """
    Update or Add Vray user attribute on every member of the <ASSET>_BKSN with
    value:
    'ASSETNAME={asset_name}', 'TYPENAME={asset_type}', '{asset_name}=sel'
    :return: None
    :rtype: None
    """
    logging.info('Updating vrayUserAttr on {}...'.format(item))
    # asset_name = path_tools.get_scene_info('asset').split('=')[-1]
    # asset_name = get_asset_name(asset)
    # asset_type = path_tools.get_scene_info('asset_type').split('=')[-1]
    asset_type_name = get_asset_type_name(asset)
    logging.info('asset_type_name: {}'.format(asset_type_name))
    update_vray_attr(item, asset)


#  ____  _  ______  _   _
# | __ )| |/ / ___|| \ | |
# |  _ \| ' /\___ \|  \| |
# | |_) | . \ ___) | |\  |
# |____/|_|\_\____/|_| \_|
def get_bksn_name(asset):
    """
    :return: BKSN Name from given asset
    :rtype: str
    """
    logging.debug('Getting bksn_name from scene info...')
    asset_name = get_asset_name(asset)
    logging.debug('{}asset_name: {}'.format(SPACE, asset_name))

    bksn_name = '_'.join((asset_name, 'BKSN'))
    logging.debug('{}bksn_name: {}'.format(SPACE, bksn_name))
    return bksn_name


def get_static_bksn_name(asset):
    """
    :return: STATIC BKSN Name from given asset
    :rtype: str
    """
    logging.debug('Getting bksn_name from scene info...')
    asset_name = get_asset_name(asset)
    logging.debug('{}asset_name: {}'.format(SPACE, asset_name))

    bksn_name = '_'.join((asset_name, 'BKSN', 'STATIC'))
    logging.debug('{}bksn_name: {}'.format(SPACE, bksn_name))
    return bksn_name


#  _____ _ _        ____       _   _
# |  ___(_) | ___  |  _ \ __ _| |_| |__  ___
# | |_  | | |/ _ \ | |_) / _` | __| '_ \/ __|
# |  _| | | |  __/ |  __/ (_| | |_| | | \__ \
# |_|   |_|_|\___| |_|   \__,_|\__|_| |_|___/
def get_asset_path(asset):
    """
    :return: given asset's root file path
    :rtype: str
    """
    return asset.path()


def get_mod_path_from_asset(asset):
    """
    :return: given asset's mod file path
    :rtype: str
    """
    return asset.mod.path()


def get_facial_path_from_asset(asset):
    """
    :return: given asset's facial file path
    :rtype: str
    """
    return asset.fx_setup.facial.path()


def get_asset_sources_path_from_asset(asset):
    """
    :return: given asset's sources path
    :rtype: str
    """
    # asset = get_asset()
    return asset.sources.path()


def get_asset_skin_export_path_from_task(task, skin_data_folder_name='skin'):
    """
    :return: directory path to export skin data including current_task name
    :rtype: str
    """
    asset = get_asset_from_task(task)
    logging.info('asset: {}'.format(asset))

    asset_sources_path = get_asset_sources_path_from_asset(asset)
    logging.info('asset_sources_path: {}'.format(asset_sources_path))

    task_name = get_maya_task_name(task)
    logging.info('task_name: {}'.format(task_name))

    return os.path.join(asset_sources_path, task_name, skin_data_folder_name)


def get_versions(directory_path, ext):
    """
    return all .ext files in given directory
    """
    logging.info('Getting versionned files from directory:')
    logging.info('{}{}'.format(SPACE, directory_path))
    versioned_files = glob.glob('{}/*.{}'.format(directory_path, ext))
    logging.info('{}versioned_files:'.format(SPACE * 2))
    for file in versioned_files:
        logging.info('{}- {}'.format(SPACE * 3, file))


def get_latest_version(directory_path, ext):
    versions = get_versions(directory_path, ext)
    return versions[-1] if versions else None


def get_item_skin_export_path_from_task(item, task, ext=SKIN_DATA_EXT):
    """
    :return: skin data export file path located in asset/sources
    :rtype: str
    """
    item = pymel_tools.get_pymel_item(item)
    logging.info('Getting item_skin_export_path_from_task...')
    asset_path = get_asset_skin_export_path_from_task(task)
    logging.info('{}asset_path: {}'.format(SPACE, asset_path))

    if item is None:
        logging.warning('item is None. Returning asset_path: {}'.format(
            asset_path))
        return asset_path
    else:
        node_name = item.nodeName(stripNamespace=True)
        dirname = os.path.join(asset_path, node_name)
        logging.info('dirname: {}'.format(dirname))

        latest_version = get_latest_version(dirname, ext)
        logging.info('latest_version: {}'.format(latest_version))
        if latest_version is None:
            latest_version = 0

        basename = '.'.join([latest_version, ext])
        logging.info('basename: {}'.format(basename))

        item_skin_export_path = os.path.join(dirname, basename)
        logging.info('item_skin_export_path: {}'.format(item_skin_export_path))
        return item_skin_export_path
