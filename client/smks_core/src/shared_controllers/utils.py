# Standard Libraries
from typing import Callable

# Pymel
from pymel.core import PyNode
from pymel.core.nodetypes import SkinCluster, Transform

from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya
from smks_core.src.maya.core.data_formats.skin_data_type import SkinClusterTuple
from smks_core.src.pymel.core.utils import (make_skin_cluster_unique)
from smks_core.src.pymel.core.nodes.skin_cluster_utils import get_skin_clusters
from smks_core.src.maya.core.nodes.dg.deformers.skin_clusters.utils import (
    restore_skin_clusters)

# Core - Python
from smks_core.src.smks_utils.python.lists import get_list_as_string
from smks_core.src.smks_utils.python import check_type

# Core - Qt
from smks_core.src.qt.blocks.skin_cluster_input_widget import (
    SkinClusterInputWidget)


# from smks_core.src.qt.blocks import (
#     SkinClusterInputWidget)


def set_skin_cluster_combo_box(widget, skin_clusters, callback):
    """
    Set the state of the skin_clusters_combo_box depending on the amount
    of skin_clusters provided and connect the textActivated callback.
    Args:
        widget:
        skin_clusters:
        callback:

    Returns:

    """
    amount = len(skin_clusters)
    if amount < 2:
        widget.set_combo_box_state(False)
        if amount == 1:
            unique_skin_cluster = skin_clusters[0].name()
            widget.update_selected_skin_cluster(unique_skin_cluster)
    else:
        widget.set_combo_box_state(True)
        skin_cluster_names = [_.name() for _ in skin_clusters]
        widget.update_skin_clusters(skin_cluster_names)
        widget.skin_clusters_combo_box.textActivated.connect(callback)

    LOGGER.info(f'Returning skin_clusters: {skin_clusters}')
    return skin_clusters


def set_geometry_from_transforms_or_components(
        items: list[PyNode], widget: SkinClusterInputWidget,
        callback: Callable) -> list[SkinCluster]:
    """
    Specific controller method for SkinClusterInputWidget that allows to
    fill in the QLineEdit and QComboBox from current selection.
    Args:
        items: list of transform nodes or shape components.
        widget: SkinClusterInputWidget instance
        callback: optional callback to connect to the combo_box
    """
    label = get_list_as_string(items)
    LOGGER.info(f'label: {label}')
    widget.update_selected_geometry(label)
    skin_clusters = set()
    for item in items:
        skin_clusters.update(get_skin_clusters(item))

    LOGGER.info(f'skin_clusters: {skin_clusters}')
    return set_skin_cluster_combo_box(widget, skin_clusters, callback)


def prepare_skin_cluster_for_copy_skin(data: SkinClusterTuple) -> int:
    has_many_skin_clusters = len(data.skin_clusters) > 1
    LOGGER.info(f'has_many_skin_clusters: {has_many_skin_clusters}')

    index = None
    if has_many_skin_clusters:
        LOGGER.info(f'Making skinCluster {data.skin_cluster} unique...')
        check_type(data.geometry, Transform)
        check_type(data.skin_cluster, SkinCluster)
        skin_clusters, index = make_skin_cluster_unique(data.geometry,
                                                        data.skin_cluster)
    return index


def set_geometry_from_deformable(
        deformable: Transform, widget: SkinClusterInputWidget,
        callback: Callable, selected_components=None) -> list[SkinCluster]:
    """
    Specific controller method for SkinClusterInputWidget that allows to
    fill in the QLineEdit and QComboBox from current selection.
    Args:
        deformable:
        widget: SkinClusterInputWidget instance
        callback: optional callback to connect to the combo_box
        selected_components:
    """
    widget.update_selected_geometry(deformable.name())
    if selected_components:
        str_components = [str(_) for _ in selected_components]
        components_string = get_list_as_string(str_components)
        widget.update_selected_components(components_string)
    skin_clusters = get_skin_clusters(deformable)
    LOGGER.info(f'skin_clusters: {skin_clusters}')
    return set_skin_cluster_combo_box(widget, skin_clusters, callback)


def restore_skin_cluster_after_copy_skin(data):
    LOGGER.info(f'Restoring skinCluster {data.skin_cluster}...')
    restore_skin_clusters(data.shape_orig, data.skin_cluster,
                          data.skin_clusters, data.index, data.geometry)
