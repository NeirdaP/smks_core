import os
from smks_core.logging import LOGGER
from smks_core.maya.paths import MAYA_PATH_SEPARATOR


class DataTypes:
    SKIN = 'skin'
    MODEL = 'model'
    SHAPES = 'shapes'
    FACIAL = 'facial'
    GUIDES = 'guides'
    ASSET_STRUCTURE = 'asset_structure'


def split_path(file_path):
    """
    split_path.

    Return a list of split path parts whatever separator has been provided.
    """
    split_parts = []
    for separator in (MAYA_PATH_SEPARATOR, '\\'):
        path_parts = file_path.split(separator)
        if len(path_parts) > len(split_parts):
            split_parts = list(path_parts)
    return split_parts


def check_file(file_path):
    """Return True if given file_apth exists of False otherwise."""
    return os.path.isfile(file_path)


def check_file_exists(file_path):
    """Check if file exists."""
    return os.path.isfile(file_path)


# def get_timestamp():
#     """return current time as a timestamp yyyymmddhhmmss."""
#     timestamp = 'yyyymmddhhmmss'
#     return timestamp


def prepare_directory(dirname):
    """
    Create given directory, including missing parent directories only if it
    does not already exist
    """
    if not os.path.isdir(dirname):
        os.makedirs(dirname)


def get_project_from_scene():
    """Return project example: P:/KABARET_PROJECTS."""
    project = get_scene_info('project')
    return project


def get_current_project_from_scene_name():
    """
    OBSOLETE - Return the current project from file name.
    """
    current_project = get_project_from_scene()
    if current_project:
        LOGGER.debug("current_project: '{}'".format(current_project))
    else:
        LOGGER.warning("Unable to find current_project from file name. !!")
    return current_project


def get_asset_file_path(asset_name, drive='P:', project='current',
                        asset_type='same', version='VALID'):
    """
    OBSOLETE - Return a typical Kabaret file path from a given asset name.
    """
    if project == 'current':
        project = get_project_from_scene()

    if asset_type == 'same':
        asset_type = get_scene_info('asset_type')

    return os.path.join(drive,
                        os.path.sep,
                        'KABARET_PROJECTS',
                        project,
                        'WORK',
                        'banks',
                        'Bank',
                        asset_type,
                        asset_name,
                        'shad_anim',
                        f'{version}={asset_name}_for_anim.ma')

# Scene Info
# def get_scene_info(queried_part, path=None):
#     """Query scene name infos (project or root_name)."""
#     LOGGER.debug('Queried part: {}'.format(queried_part))
#     queriable_parts = (
#         'root', 'project', 'asset_type', 'scene_type', 'file_path',
#         'file_name', 'asset', 'version')
#     LOGGER.debug('queriable_parts: {}'.format(queriable_parts))
#     if queried_part not in queriable_parts:
#         raise NameError(
#             "queried_part '{}' is not queriable.".format(queried_part))
#     # ------------------------------------------------------------------------

#     if not path:
#         # Get scene_full_path ------------------------------------------------
#         scene_full_path = scene.get_scene_full_path()
#         if not scene_full_path:
#             LOGGER.warning("Current scene is untitled.")
#             return ''
#         LOGGER.debug('scene_full_path: {}'.format(scene_full_path))
#         # --------------------------------------------------------------------
#     else:
#         if not os.path.isfile(path):
#             RuntimeError("provided path \n'{}'\n does not exist!".format(path))
#         scene_full_path = path
#     LOGGER.debug('scene_full_path: {}'.format(scene_full_path))

#     scene_parts = split_path(scene_full_path)
#     LOGGER.debug('scene_parts: {}'.format(scene_parts))

#     file_path = '/'.join(scene_parts[:-1])
#     LOGGER.debug('file_path: {}'.format(file_path))

#     # Check Root Name --------------------------------------------------------
#     expected_root_names = ['PROJECTS', 'KABARET_PROJECTS']
#     if not scene_parts:
#         return ''
#     LOGGER.debug('scene_parts[1]: {}'.format(scene_parts[1]))
#     if scene_parts[1] not in expected_root_names:
#         raise NameError(
#             "scene_parts[1] {} is not in expected_root_names {}"
#             .format(scene_parts[1], expected_root_names))
#     # ------------------------------------------------------------------------
#     # project = scene_parts[2]

#     # asset_type = scene_parts[6]

#     # scene_type = scene_parts[-2]
#     # if scene_type == 'fx_setup':

#     # LOGGER.debug("scene_type: '{}'".format(scene_type))
#     # 'P:\KABARET_PROJECTS\SeptOn\WORK\banks\Bank\CHARS\Ours\fx_setup\facial'

#     file_name = scene_parts[-1]

#     # Get Core file name -----------------------------------------------------
#     core_file_name = file_name.split('.')[0]
#     LOGGER.debug("core_file_name: '{}'".format(core_file_name))
#     # ------------------------------------------------------------------------

#     # Get Version ------------------------------------------------------------
#     version = ''
#     version_parts = core_file_name.split('=')
#     LOGGER.debug('version_parts: {}'.format(version_parts))
#     # ------------------------------------------------------------------------

#     if version_parts:
#         no_version_core_name = version_parts[-1]

#         LOGGER.debug('no_version_core_name: {}'.format(no_version_core_name))
#         if len(version_parts) > 1:
#             version = version_parts[0]

#     LOGGER.debug("version: '{}'".format(version))
#     # ------------------------------------------------------------------------

#     core_fn_parts = no_version_core_name.split('_')
#     asset = ''

#     LOGGER.debug('core_fn_parts[-1]: {}'.format(core_fn_parts[-1]))
#     LOGGER.debug('core_fn_parts[-2]: {}'.format(core_fn_parts[-2]))

#     if core_fn_parts[-1] == 'anim' and core_fn_parts[-2] == 'for':
#         del core_fn_parts[-1]
#         del core_fn_parts[-1]
#     elif core_fn_parts[-1] in ('mod', 'setup', 'facial'):
#         del core_fn_parts[-1]

#     asset = '_'.join(core_fn_parts)

#     LOGGER.debug('asset: {}'.format(asset))

#     root_project_path = os.path.join(
#         scene_parts[0], os.path.sep, scene_parts[1])
#     if queried_part == 'root':
#         return root_project_path
#     elif queried_part == 'project':
#         return scene_parts[2]
#     elif queried_part == 'scene_type':
#         return scene_parts[-2]
#     elif queried_part == 'asset':
#         return asset
#     elif queried_part == 'asset_type':
#         return scene_parts[6]
#     elif queried_part == 'file_path':
#         return file_path
#     elif queried_part == 'file_name':
#         return file_name
#     elif queried_part == 'version':
#         return version
