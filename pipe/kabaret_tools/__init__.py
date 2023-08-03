# Kabaret Tools
import os
from smks_core.logging import LOGGER, SPACE
from smks_core.utils.maya import attributes as maya_attributes
from smks_core.pipe import attributes as pipe_attributes
from smks_core.pipe import SKIN_DATA_EXT
from smks_core.pipe import versioning
from smks_core.utils.maya import pymel_tools
from . import organ_tools
from . import burrow_tools


class PipeTaskTypeError(Exception):
    def __init__(self, instance):
        super(PipeTaskTypeError, self).__init__(
            'Expected an Organ or Burrow task type, got: {}.'.format(
                type(instance)))


class KabaretFlowError(Exception):
    def __init__(self, message):
        super(KabaretFlowError, self).__init__(message)


def is_organ_task(task):
    from smks_studio.flow.organ.project.bank.asset_task import AssetTask
    if isinstance(task, AssetTask):
        return True
    return False


def is_burrow_task(task):
    from smks_studio.flow.common.task import Task
    if isinstance(task, Task):
        return True
    return False


def is_organ_asset(asset):
    from smks_studio.flow.organ.project.bank.asset_task import AssetTask
    if isinstance(asset, AssetTask):
        return True
    return False


def is_burrow_asset(asset):
    # from smks_studio.flow.common.task import Task
    from smks_studio.flow.burrow.project.asset import Asset
    if isinstance(asset, Asset):
        return True
    return False


#  _____         _
# |_   _|_ _ ___| | __
#   | |/ _` / __| |/ /
#   | | (_| \__ \   <
#   |_|\__,_|___/_|\_\
# def get_current_task():
#     """
#     Return the current_task instance when in a maya scene open with Kabaret.
#     """
#     from smks_studio.flow.common.dcc_scripts.maya.process.startup \
#         import _SESSION
#     kabaret_parent = _SESSION.kabaret_context._mng.parent
#     try:
#         task = kabaret_parent.get_task()
#         LOGGER.debug('Trying to identify burrow task...')
#         if is_burrow_task(task):
#             LOGGER.debug('Returning Burrow Task...')
#             return task
#         else:
#             LOGGER.debug('kabaret_parent')
#     except Exception:
#         LOGGER.debug('Trying to identify organ task...')
#         if is_organ_task(kabaret_parent):
#             LOGGER.debug('Returning Organ Task...')
#             return kabaret_parent
#         else:
#             LOGGER.debug('Not organ task')
#
#     raise PipeTaskTypeError(kabaret_parent)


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
    LOGGER.debug(f'parent: {parent}')

    if parent:
        if isinstance(parent, object_types):
            LOGGER.debug(f'Returning parent: {parent}')
            return parent
        return find_closest_parent_of_type(parent, object_types)

    return None


def get_current_task():
    from smks_studio.flow.common.dcc_scripts.maya.process.startup import \
        _SESSION
    from smks_studio.flow.common.task import Task
    task = find_closest_parent_of_type(_SESSION.kabaret_context, Task)
    LOGGER.debug(task)
    return task


def get_project_from_task(task):
    return task.root().project()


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
        LOGGER.error('Unidentified pipe task: {}'.format(task))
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
'''
Burrow
asset.get_task_of_type(task_type)
asset.get_task(task_name)
'''


def get_asset_from_task(task):
    """
    Return current asset from Maya Kabaret current_task.
    """
    LOGGER.debug('Getting Asset instance from task ({}): {}'.format(
        task.name(), task))
    LOGGER.debug('task_asset: {}'.format(task.asset))
    asset = find_attr_in_flow(task, 'asset')
    LOGGER.debug('find_attr_in_parents(task, \'asset\'): {}'.format(asset))
    return asset


def get_asset_from_flow_shad_anim(flow_shad_anim):
    """
    Return current asset from Kabaret flow_shad_anim instance.
    """
    asset = flow_shad_anim.asset
    LOGGER.debug('asset (hook): {}'.format(asset))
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
        LOGGER.debug('asset: {}'.format(asset))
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
    # asset = get_asset(flow_shad_anim)
    LOGGER.debug('asset: {}'.format(asset))

    asset_name = asset.name()
    LOGGER.debug('asset_name: {}'.format(asset_name))
    return asset_name


def get_asset_type(asset):
    """
    Return the given asset's object type
    """
    asset_type = type(asset)
    LOGGER.debug('asset_type: {}'.format(asset_type))
    return asset_type


def get_asset_type_name(asset):
    """
    Return a string of the givent asset's type
    """
    from smks_studio.flow.organ.project.bank.asset_task import AssetTask
    from smks_studio.flow.burrow.project.asset import Asset

    if isinstance(asset, AssetTask):
        return organ_tools.get_asset_type_name(asset)
    if isinstance(asset, Asset):
        return burrow_tools.get_asset_type_name(asset)
    raise RuntimeError("What the fork is this object {} ??".format(asset))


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
    if is_organ_asset(asset):
        return asset.get_vray_user_attributes_str()
    elif is_burrow_asset(asset):
        raise NotImplementedError(
            'Cannot get vray_attr_value from burrow asset')


def update_vray_attr(item, asset):
    """
    Update given item's vrayUserAttribute value
    :return: item's Vray Attribute.
    :rtype: None
    """
    # Get  attr full name
    vray_user_attr = pipe_attributes.get_item_vray_user_attr_name(item)

    # Update
    LOGGER.debug("Updating vray_user_attr: '{}'...".format(vray_user_attr))
    value = compute_vray_attr_value(asset)
    LOGGER.debug('value: {}'.format(value))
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
    LOGGER.debug('Updating vrayUserAttr on {} (type: {})...'.format(
        item, item.type()))
    # asset_name = path_tools.get_scene_info('asset').split('=')[-1]
    # asset_name = get_asset_name(asset)
    # asset_type = path_tools.get_scene_info('asset_type').split('=')[-1]
    asset_type_name = get_asset_type_name(asset)
    LOGGER.debug('asset_type_name: {}'.format(asset_type_name))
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
    LOGGER.warning('DEPRECATED, please use get_bake_output_name function '
                   'instead.')
    LOGGER.debug('Getting bksn_name from scene info...')
    asset_name = get_asset_name(asset)
    LOGGER.debug('{}asset_name: {}'.format(SPACE, asset_name))

    bksn_name = '_'.join((asset_name, 'BKSN'))
    LOGGER.debug('{}bksn_name: {}'.format(SPACE, bksn_name))
    return bksn_name


def get_bake_output_name(asset):
    return asset.get_bake_output_set_name()


def get_static_bksn_name(asset):
    """
    :return: STATIC BKSN Name from given asset
    :rtype: str
    """
    LOGGER.debug('Getting bksn_name from scene info...')
    asset_name = get_asset_name(asset)
    LOGGER.debug('{}asset_name: {}'.format(SPACE, asset_name))

    bksn_name = '_'.join((asset_name, 'BKSN', 'STATIC'))
    LOGGER.debug('{}bksn_name: {}'.format(SPACE, bksn_name))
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
    LOGGER.debug('asset: {}'.format(asset))

    asset_sources_path = get_asset_sources_path_from_asset(asset)
    LOGGER.debug('asset_sources_path: {}'.format(asset_sources_path))

    return asset_sources_path


def get_asset_skin_export_path_from_task(task):
    """
    :return: directory path to export skin data including current_task name
    :rtype: str
    """
    asset_sources_path = get_asset_sources_path_from_task(task)

    task_name = get_maya_task_name(task)
    LOGGER.debug('task_name: {}'.format(task_name))

    return os.path.join(asset_sources_path, task_name)


def get_item_skin_export_path_from_task(item, task, ext=SKIN_DATA_EXT):
    """
    :return: skin data export file path located in asset/sources
    :rtype: str
    """
    item = pymel_tools.get_pymel_item(item)
    LOGGER.debug('Getting item_skin_export_path_from_task...')
    asset_path = get_asset_skin_export_path_from_task(task)
    LOGGER.debug('{}asset_path: {}'.format(SPACE, asset_path))

    if item is None:
        LOGGER.warning('item is None. Returning asset_path: {}'.format(
            asset_path))
        return asset_path
    else:
        node_name = item.nodeName(stripNamespace=True)
        dirname = os.path.join(asset_path, node_name)
        LOGGER.debug('dirname: {}'.format(dirname))

        latest_version = versioning.get_latest_version(dirname, ext)
        LOGGER.debug('latest_version: {}'.format(latest_version))
        if latest_version is None:
            latest_version = '{:0>3}'.format(1)

        basename = '.'.join([latest_version, ext])
        LOGGER.debug('basename: {}'.format(basename))

        item_skin_export_path = os.path.join(dirname, basename)
        LOGGER.debug('item_skin_export_path: {}'.format(item_skin_export_path))
        return item_skin_export_path
