import os

from maya import cmds, mel

# Utils
from smks_core.src.smks_utils.files import split_path
from smks_core.src.smks_utils.logging import LOGGER

# Pipe
from smks_core.src.pipe import (DataType, retrieve_task_type_from_pipe,
                                get_task_skin_file_path,
                                get_task_model_file_path)

# Maya
from smks_core.src.maya.core.plugins import load_plugin


def import_file(file_path, namespace='default_import_namespace'):
    """Import File."""
    return cmds.importFile(file_path,
                           namespace=namespace,
                           ignoreVersion=True,
                           mergeNamespacesOnClash=False,
                           renameAll=True,
                           preserveReferences=True,
                           returnNewNodes=True)


def export_obj(file_path):
    """
    Export selected as obj file
    Note: mel.eval allows to specify options to avoid exporting materials
    """
    load_plugin('objExport')
    dirname = os.path.dirname(file_path)
    if not os.path.isdir(dirname):
        message = ('Required dirname: {} does not exist'.format(dirname))
        LOGGER.warning(message)
        # raise RuntimeError(message)
        os.mkdir(dirname)
    options = ('groups=0;ptgroups=0;materials=0;smoothing=0;normals=0')
    return mel.eval('file -force -options "{}" -typ "OBJexport" -es "{}";'
                    .format(options, file_path.replace('\\', '/')))


def reference_file(file_path, namespace='default_reference_namespace'):
    """Import a File as a reference."""
    cmds.createReference(file_path, namespace=namespace)


def get_normalized_maya_path(file_path) -> str:
    """
    First normalizes given file path and then converts it to a maya_path (
    using / separators instead of \)
    Args:
        file_path:

    Returns: Normalized maya path
    """
    normalized_file_path = os.path.normpath(file_path)
    maya_file_path = normalized_file_path.replace('\\', MAYA_PATH_SEPARATOR)
    return maya_file_path


MAYA_PATH_SEPARATOR = '/'


def get_windows_path(maya_file_path):
    """
    :return: file path using exclusively '\\' separators
    :rtype: str
    """
    win_path = maya_file_path.replace('/', '\\')
    return win_path


def get_maya_path(windows_file_path):
    """
    :return: file path using exclusively '/' separators
    :rtype: str
    """
    maya_path = windows_file_path.replace('\\', '/')
    return maya_path


def get_scene_full_path() -> str:
    return cmds.file(query=True, sceneName=True)


def get_default_file_path(asset_data_directory, scene_type: DataType,
                          version='VALID', item=None, versioned=False):
    """Get Default File Path."""
    current_task_name = retrieve_task_type_from_pipe()

    facial_directory_path = None
    if scene_type == DataType.FACIAL:
        from smks_core.src.pipe.kabaret.burrow.directories import (
            get_facial_file_path)
        from smks_core.src.pipe.kabaret.burrow.tasks import (
            retrieve_current_burrow_task)
        current_task = retrieve_current_burrow_task()
        facial_directory_path = get_facial_file_path(current_task)

    file_path = get_file_path_from_settings(
            asset_data_directory, item, versioned, scene_type,
            current_task_name, facial_directory_path=facial_directory_path)
    return get_normalized_maya_path(file_path)


def split_maya_path(file_path):
    """
    split_path.

    Return a list of split path parts whatever separator has been provided.
    """
    return split_path(file_path, separators=[MAYA_PATH_SEPARATOR, '\\'])


def get_item_task_file_path(asset_data_directory, scene_type, item):
    try:
        node_name = item.nodeName(stripNamespace=True)
    except AttributeError:
        node_name = item.split(':')[-1].split('.')[0]

    task_name = retrieve_task_type_from_pipe()

    if scene_type == DataType.SKIN:
        return get_task_skin_file_path(asset_data_directory, task_name,
                                       node_name)
    elif scene_type == DataType.MODEL:
        return get_task_model_file_path(asset_data_directory, task_name,
                                        node_name)


def get_file_path_from_settings(asset_data_directory, item, versioned,
                                scene_type, current_task_name,
                                facial_directory_path=None) -> str:
    """

    Args:
        asset_data_directory:
        item:
        versioned:
        scene_type:
        current_task_name:
        facial_directory_path:

    Returns:
        Directory path (example: )

    """
    if item or versioned:
        item_task_file_path = get_item_task_file_path(asset_data_directory,
                                                      scene_type, item)
        return item_task_file_path

    if current_task_name == scene_type:
        return asset_data_directory

    elif scene_type == DataType.SHAPES:
        raise NotImplementedError('PLease use '
                                  'file_paths.get_shapes_file_path() '
                                  'function instead.')
        # return get_shapes_file_path(current_task_name)

    directory_path = asset_data_directory.replace(current_task_name,
                                                  scene_type)
    if scene_type == DataType.FACIAL:
        if not facial_directory_path:
            raise ValueError(f'Expected a facial_directory_path, '
                             f'got: {facial_directory_path}')
        directory_path = facial_directory_path

    return directory_path
