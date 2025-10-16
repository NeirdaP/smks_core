from typing import List

from maya import cmds
from pymel.core.nodetypes import Transform

from smks_core.src.headless.linguistics import plural
from smks_core.src.logging.singletons import LOGGER

from smks_core.src.maya.nodes.deformers.skin_clusters.get.pymel import (
    sort_skinned_and_non_skinned_items)
from smks_core.src.maya.ui.skinning_facade import SkinningViewFacade
from smks_core.src.maya.ui.skinning_utils import (
    warn_user_for_non_skinned_items)
from smks_core.src.pipe.api import \
    get_asset_task_skinning_data_directory_from_pipe
from smks_core.src.pipe.enums import TaskType
from smks_core.src.projects.JOBS.patches.config import WIRE_NAME
from smks_core.src.qt.dialogs.confirm_dialog import RoundedConfirmDialog


def get_only_skinned_items_and_warn_if_not_all(
        items: List[Transform]) -> List[Transform]:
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


def _restore_skin_weights():
    """
    If a non-empty all_skin_set has geometry members, tries to import
    saves skin weights on them.
    """
    skinning = SkinningViewFacade()
    skin_data_directory = get_asset_task_skinning_data_directory_from_pipe(
                TaskType.RIG)

    all_skin_set_members = skinning.all_skin_set_members
    if not all_skin_set_members:
        return

    amount = len(all_skin_set_members)
    print(f'Restoring skin weights on {amount} geometries.')
    try:
        skinning.import_skin_weight_on_items(all_skin_set_members, skin_data_directory)
    except Exception as e:
        print(str(e))
    finally:
        print('Successfully restored skin weights.')


def add_geometries_to_wire(geometries, wire=WIRE_NAME):
    plr = plural(geometries, singular_noun='geometry')
    label = f'geometr{plr}'
    dialog = RoundedConfirmDialog(f'Do you want to add {len(geometries)} {label} to '
                           f'the {wire} deformer?')
    if dialog.exec_():
        for geometry in geometries:
            LOGGER.info(f'Adding geometry: {geometry} to wire: {wire}')
            if not isinstance(geometry, Transform):
                raise TypeError(f'Expected Transform, got: {geometry}')
            cmds.deformer(wire, edit=True, frontOfChain=True,
                          g=geometry.name())
