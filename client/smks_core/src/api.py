# Standard Libraries
import os
from pathlib import Path
from typing import NamedTuple

# Core
from pymel.core.nodetypes import Transform

# Core - Exceptions
from smks_core.src.exceptions import NoSkinClusterError, NoSkinWeightsData

# Core - Maya
from smks_core.src.maya.nodes.deformers.get import get_deformers_weights
from smks_core.src.maya.nodes.deformers.skin_clusters.get.pymel import (
    get_skin_clusters)
from smks_core.src.maya.nodes.deformers.skin_clusters.utils import (
    import_skin_weights_from_file)

# Pipe
from smks_core.src.pipe.api import (get_task_type_from_pipe,
                                    get_asset_data_directory_from_pipe,
                                    get_initialized_pipe_directory)
from smks_core.src.pipe.enums import TaskType
from smks_core.src.pipe.file_paths import get_task_skin_file_path

# Core - Files
from smks_core.src.files.utils import prepare_directory
from smks_core.src.files.versionning import (
    get_latest_file_path_from_directory)
from smks_core.src.python.json_tools import write_json_file
from smks_core.src.python.object_types import check_type


def export_skin_weights_to_file(item: Transform, file_path: Path) -> Path:
    """
    Export skin data as a json_file.
    Note: Supports several skinClusters on a single mesh.
    Args:
        item:
        file_path:

    Returns:
        File path to the exported skin weights data, or None if no skinCluster.

    Raises:
        NoSkinClusterError: if item is not deformed by any skinCluster.
        NoSkinWeightsData: if no skinWeights data could be found from item.

    """
    skin_clusters = get_skin_clusters(item)
    if not skin_clusters:
        raise NoSkinClusterError(f'Item: {item} is not deformed by any '
                                 f'skinCluster.')

    # for skin_cluster in skin_clusters:
    #     optimize_skin_cluster_weights_export_data(skin_cluster)

    weights_data = get_deformers_weights(item)
    if not weights_data:
        raise NoSkinWeightsData(f'No weights_data could be found from item '
                                f'{item}.')
    head, tail = os.path.split(file_path)
    prepare_directory(head)
    write_json_file(weights_data, file_path)

    return Path(file_path)


def transfer_skin(source_geometry, dest_geometry, remap='.*;$1_glm'):
    """
    Transfer skin weights from source_geometry to dest_geometry
    Args:
        source_geometry: maya geometry deformed by a skinCluster
        dest_geometry: maya geometry that already has a skinCluster on it
        remap:
    """
    task_name = get_task_type_from_pipe()
    asset_data_directory = get_asset_data_directory_from_pipe()
    skin_export_path = get_task_skin_file_path(asset_data_directory, task_name,
                                               source_geometry)
    export_skin_weights_to_file(source_geometry, skin_export_path)

    if remap:
        # TODO - Implement
        raise NotImplementedError('Please implement a function to convert '
                                  'remap regex into a proper remap_dict to '
                                  'be passed to '
                                  'import_skin_weights_from_file function.')

    import_skin_weights_from_file(dest_geometry, skin_export_path)


def get_latest_data_file_path(data_type: NamedTuple,
                              asset_data_directory: Path,
                              task_type: TaskType):
    check_type(asset_data_directory, Path, 'asset_data_directory')
    directory = get_initialized_pipe_directory(asset_data_directory, task_type,
                                               data_type.name)
    return get_latest_file_path_from_directory(directory, data_type.ext)
