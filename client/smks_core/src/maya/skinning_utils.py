# Standard Libraries
from pathlib import Path
from typing import List

# Maya
from maya import cmds

# Pymel
from pymel import core as pm
from pymel.core.nodetypes import Transform, SkinCluster, ObjectSet

# Core
from smks_core.src.exceptions import NoSkinClusterError
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pipe.api import get_best_item_file_path
from smks_core.src.python.object_types import check_type
from smks_core.src.qt.dialogs.confirm_dialog import RoundedConfirmDialog

# Core - Maya
from smks_core.src.maya.nodes.deformers.skin_clusters.config import MirrorTuple
from smks_core.src.maya.nodes.deformers.skin_clusters.enums import (
    SurfaceAssociation, InfluenceAssociation)
from smks_core.src.maya.nodes.deformers.skin_clusters.get.pymel import (
    get_skin_cluster, sort_skinned_and_non_skinned_items)
from smks_core.src.maya.nodes.deformers.skin_clusters.utils import (
    import_skin_weights_from_file, copy_skin)
from smks_core.src.api import export_skin_weights_to_file
from smks_core.src.maya.pymel_scene import get_selected_deformables


def get_source_skin_cluster(geometry) -> SkinCluster:
    """

    Args:
        geometry:

    Returns:
        skinCluster node affecting given geometry.

    Raises:
        NoSkinClusterError: if no skinCluster node affects the geometry.
    """
    LOGGER.info(f'geometry: {geometry}')
    shapes = cmds.listRelatives(str(geometry), c=True, s=True,
                                noIntermediate=True)
    LOGGER.info(f'shapes: {shapes}')


    source_skin_cluster = get_skin_cluster(geometry)
    LOGGER.info(f'source_skin_cluster: {source_skin_cluster}')
    if not source_skin_cluster:
        raise NoSkinClusterError('Expected a skinned source geometry, '
                                 f'got: {geometry}, deformed by: '
                                 f'{source_skin_cluster}.')
    return source_skin_cluster


def import_skin_weights_on_item(skin_data_directory: Path, item: Transform,
                                ext: str, remap_dict=None):
    file_path = get_best_item_file_path(skin_data_directory, item, ext,
                                        increment_state=False)
    import_skin_weights_from_file(item, file_path, remap_dict=remap_dict)


def copy_skin_from_proxy(
        source_skin_proxy, destination_geometries,
        surface_association=SurfaceAssociation.CLOSEST_POINT,
        influence_association: tuple = (InfluenceAssociation.LABEL,
                                        InfluenceAssociation.ONE_TO_ONE),
        mirror: MirrorTuple = None):
    check_type(source_skin_proxy, Transform, 'source_skin_proxy')

    for destination_geo in destination_geometries:
        LOGGER.info(f'Copying skin weights from {source_skin_proxy} to '
                    f'{destination_geo}...')
        copy_skin(source_geo=source_skin_proxy,
                  destination_geo=destination_geo, mirror=mirror,
                  surface_association=surface_association,
                  influence_association=influence_association)


def copy_skin_from_proxy_to_selected(source_skin_proxy,
                                     mirror: MirrorTuple = None):
    destination_geometries = get_selected_deformables()
    copy_skin_from_proxy(source_skin_proxy, destination_geometries,
                         mirror=mirror)


def export_skin_weights_from_item(skin_data_directory, item,
                                  file_suffix, ext,
                                  i: int,
                                  max_value:int,
                                  incremental_export: bool=True):

    LOGGER.info(f'incremental_export: {incremental_export}...')
    file_path = get_best_item_file_path(skin_data_directory, item, ext,
            increment_state=incremental_export, file_suffix=file_suffix)
    LOGGER.info(f'file_path: {file_path}...')

    def get_status(item, progress, max_value, file_path):
        return (f'Exporting skin weights\n'
                f'item {progress}/{max_value}: {item}\n'
                f'file_path: {file_path}')

    pm.progressWindow(edit=True, progress=i,
                      status=get_status(item, i, max_value, file_path))
    return export_skin_weights_to_file(item, file_path)


def add_geometries_to_all_skin_set(geometries: List[Transform],
                                   all_skin_set: ObjectSet):
    for geometry in geometries:
        all_skin_set.add(geometry)


def warn_user_for_non_skinned_items(non_skinned, items):
    message = 'not deformed by any skinCluster.'
    if len(items) == len(non_skinned):
        if len(items) == 1:
            raise NoSkinClusterError(f'\'{items[0]}\' is {message}')
        else:
            raise NoSkinClusterError(f'items are {message}')

    message = f'{message}\nDo you want to ignore'
    if len(items) > 1:
        message = f'{len(non_skinned)}/{len(items)} items are ' \
                  f'{message} then?'
    else:
        message = f'\'{items[0]}\' is {message} it?'
    confirm_dialog = RoundedConfirmDialog(message)
    if not confirm_dialog.exec_():
        raise RuntimeError('Operation cancelled. :)')


def get_only_skinned_items_and_warn_if_not_all(items: List[Transform]) -> List[
    Transform]:
    """
    Filter given items list to return only those whose shapes are directly
    deformed by a skinCluster node.
    Call a confirm dialog to warn user if not all given items are skinned.
    Args:
        items: input items list.

    Returns:
        list of items deformed by a skinCluster.
    """
    skinned, non_skinned = sort_skinned_and_non_skinned_items(items)
    if non_skinned:
        warn_user_for_non_skinned_items(non_skinned, items)
    return skinned


def confirm_skin_cluster_weights_copy(source_skin_cluster, dest_skin_cluster):
    dialog = RoundedConfirmDialog('You are about to copy skin weights from source '
                           f'skinCluster:\n{source_skin_cluster}\nto '
                           f'destination skinCluster:\n{dest_skin_cluster}.')
    return dialog.exec_()
