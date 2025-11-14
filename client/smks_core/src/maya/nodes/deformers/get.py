# Maya
from maya import cmds

# Pymel
from pymel import core as pm
from pymel.core import PyNode

# Core
from smks_core.src.smks_utils.python import measure_elapsed_time


def get_connected_deformers(item='', deformer_type='') -> list:
    """
    Use the listConnections command to find all the deformers affecting given
    geometry.
    Args:
        item (str):
        deformer_type (str): optional. Specify a deformer type to filter.
        Default is ''.

    Returns:

    """
    intermediate_type = 'objectSet'

    if cmds.objExists(item) == 0:
        cmds.headsUpMessage("Error: Give, item doesn't exist. Can only find a "
                          "deformer from a given item.")
    shapes = cmds.listRelatives(item, shapes=True, ni=True)

    if not shapes:
        return

    searched_items = []
    for shape in shapes:
        connections = cmds.listConnections(shape, s=True, t=intermediate_type)
        if not connections:
            continue

        for connection in connections:
            sub_connections = cmds.listConnections(connection, s=True,
                                                 t=deformer_type)
            if not sub_connections:
                continue
            else:

                for sub_connection in sub_connections:
                    if sub_connection not in searched_items:
                        searched_items.append(sub_connection)
    return searched_items


def check_skinnable_geometries(transforms):
    for transform in transforms:
        shapes = pm.listRelatives(transform, s=True)
        no_intermediate_shapes = pm.listRelatives(transform, s=True,
                                                  ni=True)
        assert no_intermediate_shapes, (f'Expected noIntermediate shapes for '
                                        f'transform {transform}, got: '
                                        f'{no_intermediate_shapes}.')


# def get_history_deformers(item: Transform) -> list:
#     """
#     Use the listHistory command to find all the deformers affecting given
#     geometry.
#     Args:
#         item:
#
#     Returns:
#
#     """
#     shapes = item.getShapes()
#     history = pm.listHistory(item)
#     deformers = []
#     for connection in history:
#         connection_type = connection.type()
#         if connection_type in ('skinCluster', ):
#             deformers.append(connection)
#         else:
#             LOGGER.warning(f'{connection} ({connection_type}) is not a valid '
#                         f'deformer.')
#     return deformers

@measure_elapsed_time
def get_history_deformers(geometry_transform: str):
    # Get history, filter to deformers
    history = cmds.listHistory(geometry_transform, pruneDagObjects=True) or []

    # Filter known deformers (could be extended)
    deformers = cmds.ls(history,
                        type=['skinCluster', 'blendShape', 'ffd', 'cluster',
                              'nonLinear', 'wire', 'sculpt', 'wrap',
                              'deltaMush'])
    return deformers or []


def get_deformer_weights(item, deformer):
    raise NotImplementedError('Please implement first.')


def get_single_influenced_items(items: list[PyNode]) \
        -> list[tuple[PyNode, list[pm.nt.Joint]]]:
    """
    Args:
        items: List of maya items

    Returns:
        items that have only one active influence Useful to switch for a
        constraint to reduce evaluation time.
    """
    if not items:
        raise RuntimeError('No items given.')

    not_skinned_items = []
    single_influenced_items = []
    for item in items:
        # listHistory
        history_inputs = pm.listHistory(item)
        item_skinned = False
        for history_input in history_inputs:
            if pm.objectType(history_input) == 'skinCluster':
                item_skinned = True

        if item_skinned:
            # get item skinCluster influences
            influences = pm.skinCluster(item, q=True, inf=True)

            if len(influences) == 1:
                single_influenced_items.append((item, influences[0]))
        else:
            not_skinned_items.append(item)

    return single_influenced_items
