# Standard Libraries
import os
from pathlib import Path

# Maya - DCC
from maya import cmds, mel


# Utils
from smks_core.src.smks_utils.files import split_path
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.python import get_timestamp


# Pipe
from smks_core.src.pipe import (DataType, retrieve_task_type_from_pipe,
                                get_task_skin_file_path,
                                get_task_model_file_path, CLEAN_BACKUP_GRP,
                                retrieve_obj_export_temp_directory)

# Local Imports
from .plugins import load_plugin
from .nodes.attributes.utils import set_attribute
from .nodes.dag.create_items import create_system_grp
from .nodes.dag.hierarchy import get_parent
from .nodes.transform_utils import parent_dag_nodes


def import_file(file_path, namespace='default_import_namespace'):
    """Import File."""
    return cmds.file(file_path,
                     i=True,
                     namespace=namespace,
                     ignoreVersion=True,
                     mergeNamespacesOnClash=False,
                     renameAll=True,
                     preserveReferences=True,
                     returnNewNodes=True)


def export_obj(file_path: Path):
    """
    Export selected as obj file
    Note: mel.eval allows to specify options to avoid exporting materials
    """
    load_plugin('objExport')
    parent = file_path.parent
    if not parent.is_dir():
        LOGGER.warning(f'Required dirname: {parent} does not exist')
        parent.mkdir(parents=True, exist_ok=True)
    options = 'groups=0;ptgroups=0;materials=0;smoothing=0;normals=0'
    return mel.eval(f'file -force -options "{options}" -typ "OBJexport" -es '
                    f'"{file_path.as_posix()}";')


def export_item(item: str, backup_grp_name=CLEAN_BACKUP_GRP):
    # parents = pm.listRelatives(item, parent=True)
    # parent = parents[0] if parents else None
    item_nice = item.replace('|', '_')
    item_short = item

    # Export item into an obj file
    cmds.select(item, r=True)
    temp_dir = retrieve_obj_export_temp_directory()
    # exported_obj_file = export_obj(os.path.join(temp_dir, f'{item_nice}.obj'))
    path = Path(temp_dir, f'{item_nice}.obj')
    exported_obj_file = export_obj(path)
    imported_nodes = import_file(exported_obj_file)

    _check_imported_nodes(imported_nodes)

    clean_item = imported_nodes[0]

    # Rename
    cmds.rename(item, '_'.join([item_nice, get_timestamp()]))
    cmds.rename(clean_item, item_short)

    # Re parent _clean_item like original item was
    parent = get_parent(item)
    if parent:
        parent_dag_nodes(clean_item, parent)

    if backup_grp_name:
        if not cmds.objExists(backup_grp_name):
            backup_grp = create_system_grp(backup_grp_name)
        else:
            backup_grp = backup_grp_name
        parent_dag_nodes(item, backup_grp)
        set_attribute(backup_grp, "v", False)

    if clean_item.shortName() != item_short:
        raise RuntimeError(f'clean_item "{clean_item.shortName()}" does not '
                           f'have expected short name "{item_short}"')

    LOGGER.info(f'Cleaned item: "{clean_item}" and backup the original item '
                f'as "{item}"')
    return clean_item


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


def get_scene_full_path() -> Path:
    return Path(cmds.file(query=True, sceneName=True))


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


def _check_imported_nodes(imported_nodes: list):
    if not imported_nodes:
        raise RuntimeError('Nothing was imported')
    if len(imported_nodes) > 2:
        raise RuntimeError('More than 2 nodes have been imported')


def compute_export_basename():
    file_path = cmds.file(q=True, sn=True)
    if not file_path:
        asset_name = 'NewScene'
    else:
        asset_name = os.path.basename(file_path).split('.')[0]
    return asset_name
