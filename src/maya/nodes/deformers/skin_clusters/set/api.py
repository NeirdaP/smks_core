from typing import Dict

from maya import cmds
from maya.api.OpenMaya import (MIntArray, MDoubleArray, MSelectionList,
                               MFnSingleIndexedComponent, MFn, MDagPath)
from maya.api.OpenMayaAnim import MFnSkinCluster

from smks_core.src.linguistics.english.tools import print_list
from smks_core.src.logging import LOGGER
from smks_core.src.maya.nodes.dag.shapes.get.cmds import get_shape_from_transform
from smks_core.src.python.lists import check_list_items_order, get_index_dict
from smks_core.src.python.object_types import check_type


def _get_influences_m_int_array(influences) -> MIntArray:
    """
    # Define an index MIntArray for all influences.
    Args:
        influences:

    Returns (MIntArray):
        Array of integers.
    """
    influences_m_int_array = MIntArray()
    [influences_m_int_array.append(i) for i in range(len(influences))]
    return influences_m_int_array


def _get_weights_m_double_array(comp_ids, inf_count,
                                weights_dict) -> MDoubleArray:
    """
    # populate the MDoubleArray entirely with zeroes first, then just update
    # the needed indices
    Returns (MDoubleArray):
        Array of weights (double)
    """
    weights_m_double_array = MDoubleArray(len(comp_ids) * inf_count, 0)
    for c, comp_id in enumerate(comp_ids):
        start_id = c * inf_count
        assert isinstance(start_id, int), (f'Expected start_id of type int, '
                                           f'got: {start_id} {type(start_id)}')

        for inf_id, weight in weights_dict[comp_id].items():
            assert isinstance(inf_id, int), (
                f'Expected inf_id of type int, got: {inf_id} {type(inf_id)}')
            weights_m_double_array[start_id + inf_id] = weight
    return weights_m_double_array


# def set_skin_cluster_weights(geometry: str, skin_cluster: str,
#                              influences: list,
#                              weights_dict: Dict[int, Dict[int, float]]):
#     check_type(geometry, str, 'geometry')
#     check_type(skin_cluster, str, 'skin_cluster')
#     check_type(influences, list, 'influences')
#     check_type(weights_dict, dict, 'weights_dict')
#
#     LOGGER.info(f'Setting skinCluster: {skin_cluster} weights...')
#     print_list(influences, 'influences')
#
#     # number of vertices as an int
#     vertices_amount = cmds.polyEvaluate(geometry, vertex=True)
#
#     # the components must be done in order
#     comp_ids = sorted(weights_dict)
#
#     # you'll need to know the total number of influences in the cluster
#     reorder_dict = {}
#     if influences:
#         sc_influences = cmds.skinCluster(skin_cluster, q=True, influence=True)
#         errors, report = check_list_items_order(influences, sc_influences)
#         if errors:
#             get_list_as_string(errors)
#             LOGGER.error('Some errors occurred with influences order. Using '
#                          'reorder_dict')
#             print_dict(reorder_dict, 'reorder_dict')
#             reorder_dict = get_index_dict(influences, sc_influences)
#             # raise InfluenceOrderError(errors)
#         else:
#             LOGGER.info('Provided influences\' order is correct.')
#     else:
#         LOGGER.warning('Implementation works best if influences are '
#                        'provided through the influences argument.')
#         influences = cmds.skinCluster(skin_cluster, query=True, inf=True)
#
#     inf_count = len(influences)
#
#     influences_m_int_array = _get_influences_m_int_array(influences)
#     LOGGER.info(f'influences_m_int_array: {influences_m_int_array}')
#     print_dict(reorder_dict, 'reorder_dict')
#     if reorder_dict:
#         influences_m_int_array = MIntArray(list(reorder_dict.values()))
#     LOGGER.info(f'influences_m_int_array (after reorder): '
#                 f'{influences_m_int_array}')
#
#     weights_m_double_array = _get_weights_m_double_array(comp_ids,
#                                                          inf_count,
#                                                          weights_dict)
#     m_selection_list = MSelectionList()
#     m_selection_list.add(geometry)
#     m_selection_list.add(skin_cluster)
#
#     geometry_m_dag_path = m_selection_list.getDagPath(0)
#     skin_cluster_m_object = m_selection_list.getDependNode(1)
#     skin_cluster_mfn = MFnSkinCluster(skin_cluster_m_object)
#
#     comp_ids = [c for c in range(vertices_amount)]

def set_skin_cluster_weights(geometry: str, skin_cluster: str,
                             influences: list,
                             weights_dict: Dict[int, Dict[int, float]]):
    check_type(geometry, str, 'geometry')
    check_type(skin_cluster, str, 'skin_cluster')
    check_type(influences, list, 'influences')
    check_type(weights_dict, dict, 'weights_dict')

    LOGGER.info(f'Setting skinCluster: {skin_cluster} weights...')
    print_list(influences, 'influences')

    # Prepare geometry (determine type and component count)
    geometry_m_dag_path, component_type, component_count = (
        _prepare_geometry_for_weights(geometry))

    # Prepare weights (reordering influences, creating MIntArray and
    # MDoubleArray)
    influences_m_int_array, weights_m_double_array = _prepare_weights(
        skin_cluster, influences, weights_dict, component_count)

    # Assign weights to the skin cluster
    _assign_weights(geometry_m_dag_path, skin_cluster, component_type,
                    component_count, influences_m_int_array,
                    weights_m_double_array)


def _prepare_geometry_for_weights(geometry: str) -> tuple:
    """
    Prepares the geometry for setting weights by identifying type and component
    count.

    Args:
        geometry: Name of the geometry node.

    Returns:
        A tuple containing:
            - geometry_m_dag_path: MDagPath of the geometry.
            - component_type: Type of component (e.g., kMeshVertComponent,
            kCurveCVComponent).
            - component_count: Number of components (vertices or CVs).
    """
    geometry = get_shape_from_transform(geometry)

    geometry_type = cmds.nodeType(geometry)

    m_selection_list = MSelectionList()
    m_selection_list.add(geometry)

    geometry_m_dag_path = m_selection_list.getDagPath(0)

    if geometry_type == 'mesh':
        component_type = MFn.kMeshVertComponent
        component_count = cmds.polyEvaluate(geometry, vertex=True)
    elif geometry_type == 'nurbsCurve':
        component_type = MFn.kCurveCVComponent
        spans = cmds.getAttr(f"{geometry}.spans")
        degree = cmds.getAttr(f"{geometry}.degree")
        component_count = spans + degree
    else:
        raise ValueError(f"Unsupported geometry type: {geometry_type}")

    return geometry_m_dag_path, component_type, component_count


def _prepare_weights(skin_cluster: str, influences: list,
                     weights_dict: Dict[int, Dict[int, float]],
                     component_count: int) -> tuple:
    """
    Prepares weights and influence arrays for assignment.

    Args:
        skin_cluster: Name of the skin cluster.
        influences: List of influences.
        weights_dict: Dictionary of weights.
        component_count: Number of components.

    Returns:
        A tuple containing:
            - influences_m_int_array: MIntArray of influence indices.
            - weights_m_double_array: MDoubleArray of weights.
    """
    # Handle influence reordering
    reorder_dict = {}
    if influences:
        sc_influences = cmds.skinCluster(skin_cluster, q=True, influence=True)
        errors, report = check_list_items_order(influences, sc_influences)
        if errors:
            LOGGER.error('Some errors occurred with influences order. Using '
                         'reorder_dict')
            reorder_dict = get_index_dict(influences, sc_influences)
        else:
            LOGGER.info('Provided influences\' order is correct.')
    else:
        LOGGER.warning('Influences not provided. Using default skinCluster '
                       'influences.')
        influences = cmds.skinCluster(skin_cluster, query=True, inf=True)

    inf_count = len(influences)
    influences_m_int_array = _get_influences_m_int_array(influences)
    if reorder_dict:
        influences_m_int_array = MIntArray(list(reorder_dict.values()))

    weights_m_double_array = _get_weights_m_double_array(sorted(weights_dict),
                                                         inf_count,
                                                         weights_dict)
    return influences_m_int_array, weights_m_double_array


def _assign_weights(geometry_m_dag_path: MDagPath, skin_cluster: str,
                    component_type: MFn, component_count: int,
                    influences_m_int_array: MIntArray,
                    weights_m_double_array: MDoubleArray):
    """
    Assigns weights to the skin cluster.

    Args:
        geometry_m_dag_path: MDagPath of the geometry.
        skin_cluster: Name of the skin cluster.
        component_type: Component type (e.g., kMeshVertComponent or
        kCurveCVComponent).
        component_count: Number of components.
        influences_m_int_array: MIntArray of influence indices.
        weights_m_double_array: MDoubleArray of weights.
    """
    m_selection_list = MSelectionList()
    m_selection_list.add(skin_cluster)
    skin_cluster_m_object = m_selection_list.getDependNode(0)
    skin_cluster_mfn = MFnSkinCluster(skin_cluster_m_object)

    # Create component object for vertices or CVs
    single_fn = MFnSingleIndexedComponent()
    components_m_object = single_fn.create(component_type)
    single_fn.addElements([c for c in range(component_count)])

    # Set weights
    skin_cluster_mfn.setWeights(geometry_m_dag_path,
                                components_m_object,
                                influences_m_int_array,
                                weights_m_double_array,
                                normalize=True)
