# Kabaret Tools
import os
from smks_core.logging import LOGGER
from smks_core.utils.maya import attributes as maya_attributes
from smks_core.pipe import attributes as pipe_attributes
from smks_core.pipe import SKIN_DATA_EXT
from smks_core.pipe import versioning
from smks_core.utils.maya import pymel_tools
from . import organ_tools
from . import burrow_tools


class PipeTaskTypeError(Exception):
    def __init__(self, instance):
        super().__init__(f'Expected an Organ or Burrow task type, got: '
                         f'{type(instance)}.')


class KabaretFlowError(Exception):
    def __init__(self, message):
        super().__init__(message)


def is_organ_task(task):
    return False
    # from smks_studio.flow.organ.project.bank.asset_task import AssetTask
    # if isinstance(task, AssetTask):
    #     return True
    # return False


def is_burrow_task(task):
    from smks_studio.flow.common.task import Task
    if isinstance(task, Task):
        return True
    return False


def is_organ_asset(asset):
    """
    Organ is deprecated thus this function always returns False.
    :param asset:
    :return: False
    """
    return False
    # from smks_studio.flow.organ.project.bank.asset_task import AssetTask
    # if isinstance(asset, AssetTask):
    #     return True
    # return False


def is_burrow_asset(asset):
    from smks_studio.flow.burrow.project.asset import Asset
    if isinstance(asset, Asset):
        return True
    return False


#  _____         _
# |_   _|_ _ ___| | __
#   | |/ _` / __| |/ /
#   | | (_| \__ \   <
#   |_|\__,_|___/_|\_\

def find_closest_parent_of_type(child, object_types):
    """
    Recursively finds the closest parent of the specified type in the flow hierarchy
    Useful to reuse components in different depth so that you can still get the same parent

    object_types can be a single type or a tuple of types

    :param flow.Object child:
    :param Iterable[T]|type[T] object_types:
    :rtype: T
    """
    parent = child._mng.parent

    if parent:
        if isinstance(parent, object_types):
            return parent
        return find_closest_parent_of_type(parent, object_types)

    return None


def get_current_task():
    from smks_studio.flow.common.dcc_scripts.maya.process.startup import \
        _SESSION
    from smks_studio.flow.common.task import Task
    task = find_closest_parent_of_type(_SESSION.kabaret_context, Task)
    return task


def get_project_from_task(task):
    if not task:
        return None
    return task.root().project()


def get_project_name(project):
    if not project:
        return None
    return project.name()


def get_project_path(project):
    return project.path()


def get_project_users_path(project):
    return os.path.join(get_project_path(project), 'AWAY', 'Users')


def get_maya_task_name(task, degree=0):
    """
    Return a string of given Kabaret task's name.
    """
    if is_organ_task(task):
        return organ_tools.get_maya_task_name(task)
    elif is_burrow_task(task):
        return burrow_tools.get_maya_task_name(task)
    else:
        raise PipeTaskTypeError(task)


def get_maya_task_path(task):
    """
    Return a string with filename
    """
    # return task._mng.__dict__.get('children').get('scene').path()
    if is_organ_task(task):
        return organ_tools.get_maya_task_path(task)
    elif is_burrow_task(task):
        return burrow_tools.get_maya_task_path(task)
    else:
        raise PipeTaskTypeError(task)


def get_path_basename_from_task(task):
    if is_burrow_task(task):
        return burrow_tools.get_path_basename_from_task(task)
    elif is_organ_task(task):
        return organ_tools.get_path_basename_from_task(task)
    else:
        LOGGER.error(f'Unidentified pipe task: {task}')
    raise PipeTaskTypeError(task)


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
    asset = find_attr_in_flow(task, 'asset')
    return asset


def get_asset_from_flow_shad_anim(flow_shad_anim):
    """
    Return current asset from Kabaret flow_shad_anim instance.
    :param flow_shad_anim: (MayaAnimActor)
    :return:
    """
    # assert isinstance(flow_shad_anim, MayaAnimActor),
    asset = flow_shad_anim.get_asset()
    return asset


def get_asset(flow_shad_anim=None):
    """
    Return current asset instance based on either current_task if inside a
    maya task scene or from the optional flow_shad_anim argument.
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
        raise RuntimeError('Unable to get asset')

    return asset


def get_project_from_asset(asset):
    if is_organ_asset(asset):
        return organ_tools.get_project_from_asset(asset)
    elif is_burrow_asset(asset):
        return burrow_tools.get_project_from_asset(asset)


def get_project_name_from_asset(asset):
    """
    :return: string of parent project related to given asset instance
    :rtype: str
    """
    if is_organ_asset(asset):
        return organ_tools.get_project_name_from_asset(asset)
    elif is_burrow_asset(asset):
        return burrow_tools.get_project_name_from_asset(asset)


def get_asset_name(asset):
    """
    Return a string of the given asset's name
    """
    asset_name = asset.name()
    return asset_name


def get_asset_type(asset):
    """
    Return the given asset's object type
    """
    asset_type = type(asset)
    return asset_type


def get_asset_type_name(asset):
    """
    Return a string of the given asset's type
    """
    from smks_studio.flow.organ.project.bank.asset_task import AssetTask
    from smks_studio.flow.burrow.project.asset import Asset

    if isinstance(asset, AssetTask):
        return organ_tools.get_asset_type_name(asset)
    if isinstance(asset, Asset):
        return burrow_tools.get_asset_type_name(asset)
    raise RuntimeError("What the fork is this object {} ??".format(asset))


def get_asset_tags(asset):
    """

    Args:
        asset (Asset): asset instance

    Returns (list): list of tags

    """
    tags_str = asset.tags.get()
    LOGGER.info(f'tags_str: {tags_str}')
    tags = tags_str.split(',')
    LOGGER.info(f'tags: {tags}')
    return tags


# __     __               _   _                _   _   _
# \ \   / / __ __ _ _   _| | | |___  ___ _ __ / \ | |_| |_ _ __
#  \ \ / / '__/ _` | | | | | | / __|/ _ \ '__/ _ \| __| __| '__|
#   \ V /| | | (_| | |_| | |_| \__ \  __/ | / ___ \ |_| |_| |
#    \_/ |_|  \__,_|\__, |\___/|___/\___|_|/_/   \_\__|\__|_|
#                   |___/
def compute_vray_attr_value(asset):
    """
    DEPRECATED
    Todo - Remove
    :return: asset's vrayUserAttribute value
    :rtype: str
    """
    if is_organ_asset(asset):
        return asset.get_vray_user_attributes_str()
    elif is_burrow_asset(asset):
        raise NotImplementedError('Cannot get vray_attr_value from burrow '
                                  'asset')


def update_vray_attr(item, asset):
    """
    DEPRECATED
    Todo - Remove
    Update given item's vrayUserAttribute value
    :return: item's Vray Attribute.
    :rtype: None
    """
    # Get  attr full name
    vray_user_attr = pipe_attributes.get_item_vray_user_attr_name(item)

    # Update
    value = compute_vray_attr_value(asset)
    maya_attributes.update_attr(vray_user_attr, value)
    return vray_user_attr


def update_item_vray_attr_from_asset(item, asset):
    """
    DEPRECATE
    Todo - Remove
    Update or Add Vray user attribute on every member of the <ASSET>_BKSN with
    value:
    'ASSETNAME={asset_name}', 'TYPENAME={asset_type}', '{asset_name}=sel'
    """
    # asset_name = path_tools.get_scene_info('asset').split('=')[-1]
    # asset_name = get_asset_name(asset)
    # asset_type = path_tools.get_scene_info('asset_type').split('=')[-1]
    asset_type_name = get_asset_type_name(asset)
    update_vray_attr(item, asset)


#  ____  _  ______  _   _
# | __ )| |/ / ___|| \ | |
# |  _ \| ' /\___ \|  \| |
# | |_) | . \ ___) | |\  |
# |____/|_|\_\____/|_| \_|
def get_bksn_name(asset):
    """
    DEPRECATED
    Todo - Remove
    :return: BKSN Name from given asset
    :rtype: str
    """
    LOGGER.warning('DEPRECATED, please use get_bake_output_name function '
                   'instead.')
    asset_name = get_asset_name(asset)
    bksn_name = '_'.join((asset_name, 'BKSN'))
    return bksn_name


def get_bake_output_name(asset):
    return asset.get_bake_output_set_name()


def get_static_bksn_name(asset):
    """
    DEPRECATED
    Todo - Remove
    :return: STATIC BKSN Name from given asset
    :rtype: str
    """
    asset_name = get_asset_name(asset)
    bksn_name = '_'.join((asset_name, 'BKSN', 'STATIC'))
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
    if is_organ_asset(asset):
        return organ_tools.get_facial_path_from_asset(asset)
    elif is_burrow_asset(asset):
        return burrow_tools.get_facial_path_from_asset(asset)
    else:
        raise PipeTaskTypeError(asset)


def get_asset_sources_path_from_asset(asset):
    """
    :return: given asset's sources path
    :rtype: str
    """
    return os.path.normpath(asset.sources.path())


def get_asset_sources_path_from_task(task):
    asset = get_asset_from_task(task)
    asset_sources_path = get_asset_sources_path_from_asset(asset)
    return asset_sources_path


def get_asset_skin_export_path_from_task(task):
    """
    :return: directory path to export skin data including current_task name
    :rtype: str
    """
    asset_sources_path = get_asset_sources_path_from_task(task)
    task_name = get_maya_task_name(task)
    return os.path.join(asset_sources_path, task_name)


def get_item_skin_export_path_from_task(item, task, ext=SKIN_DATA_EXT):
    """
    :return: skin data export file path located in asset/sources
    :rtype: str
    """
    item = pymel_tools.get_pymel_item(item)
    asset_path = get_asset_skin_export_path_from_task(task)
    if item is None:
        LOGGER.warning('item is None. Returning asset_path: {}'.format(
            asset_path))
        return asset_path
    else:
        node_name = item.nodeName(stripNamespace=True)
        dirname = os.path.join(asset_path, node_name)
        latest_version = versioning.get_latest_version(dirname, ext)
        if latest_version is None:
            latest_version = '{:0>3}'.format(1)
        basename = '.'.join([latest_version, ext])
        item_skin_export_path = os.path.join(dirname, basename)
        return item_skin_export_path


def get_asset_casting(asset_name):
    """

    Args:
        asset_name (str): name of the asset you need casting from

    Returns (tuple):
        casting
    """
    from smks_studio.flow.common.dcc_scripts.maya.process.startup import _SESSION
    context = _SESSION.kabaret_context
    LOGGER.info(f'asset_name: {asset_name}')
    try:
        prod_tracker = context.root().project().production_tracker_client()
        LOGGER.info(f'prod_tracker: {prod_tracker}')
        # all_assets = prod_tracker.get_assets()
        # if not asset_name in all_assets:
        #     raise NameError(f'asset: {asset_name} does not exist in Kitsu '
        #                     f'project.')
        asset_id = prod_tracker.find_asset_id(asset_name)
        full_casting = prod_tracker.get_asset_casting(asset_id)
        LOGGER.info(f'full_casting: {full_casting}')
        return tuple([name for name, id in full_casting])
    except Exception as e:
        LOGGER.error(str(e))
        raise ValueError(f'Unable to get casting from asset_name: {asset_name}.'
                         )


def get_assets():
    from smks_studio.flow.common.dcc_scripts.maya.process.startup import (
        _SESSION)
    context = _SESSION.kabaret_context
    prod_tracker = context.root().project().production_tracker_client()
    return prod_tracker.get_assets()
