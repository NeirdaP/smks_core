# Standard Libraries
import os
from pathlib import Path

# Pymel
from pymel.core.nodetypes import Transform

# Core - Exception
from smks_core.src.exceptions import NoSkinWeightsData

# Core - Files
from smks_core.src.smks_utils.files import prepare_directory, write_json_file

# Core - Maya - Nodes
from smks_core.src.maya.nodes import (get_deformers_weights, get_skin_clusters,
                                      NoSkinClusterError)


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
