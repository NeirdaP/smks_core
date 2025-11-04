from typing import List

from pymel.core.nodetypes import Transform

from smks_core.src.maya.nodes.exceptions import NoSkinClusterError

from smks_core.src.maya.nodes.deformers.skin_clusters.get.pymel import (
    sort_skinned_and_non_skinned_items)

from smks_core.src.qt.dialogs.confirm_dialog import RoundedConfirmDialog


def _restore_skin_weights():
    """
    If a non-empty all_skin_set has geometry members, tries to import
    saves skin weights on them.
    """
    # skinning = SkinningViewFacade()
    # skin_data_directory = get_asset_task_skinning_data_directory_from_pipe(
    #             TaskType.RIG)
    #
    # all_skin_set_members = skinning.all_skin_set_members
    # if not all_skin_set_members:
    #     return
    #
    # amount = len(all_skin_set_members)
    # print(f'Restoring skin weights on {amount} geometries.')
    # try:
    #     skinning.import_skin_weight_on_items(all_skin_set_members, skin_data_directory)
    # except Exception as e:
    #     print(str(e))
    # finally:
    #     print('Successfully restored skin weights.')
    raise DeprecationWarning('Please use '
                             'SkinningViewFacade.restore_skin_weights() '
                             'instead.')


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
