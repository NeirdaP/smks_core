from typing import List, Dict

from maya.api import OpenMaya as om, OpenMayaAnim as omAnim
from maya import cmds

from smks_core.logging import LOGGER
from smks_core.python.dicts import print_dict
from smks_core.python.lists import (check_list_items_order, get_list_as_string,
                                    print_list, _get_index_dict)
from smks_core.python.object_types import check_type


def _get_influences_m_int_array(influences) -> om.MIntArray:
    """
    # Define an index MIntArray for all influences.
    Args:
        influences:

    Returns (om.MIntArray):
        Array of integers.
    """
    influences_m_int_array = om.MIntArray()
    [influences_m_int_array.append(i) for i in range(len(influences))]
    return influences_m_int_array


def _get_weights_m_double_array(comp_ids, inf_count,
                                weights_dict) -> om.MDoubleArray:
    """
        # populate the MDoubleArray entirely with zeroes first, then just update
    # the needed indices
    Returns (om.MDoubleArray):
        Array of weights (double)
    """
    weights_m_double_array = om.MDoubleArray(len(comp_ids) * inf_count, 0)
    for c, comp_id in enumerate(comp_ids):
        start_id = c * inf_count
        assert isinstance(start_id, int), (f'Expected start_id of type int, '
                                           f'got: {start_id} {type(start_id)}')

        for inf_id, weight in weights_dict[comp_id].items():
            assert isinstance(inf_id, int), (
                f'Expected inf_id of type int, got: {inf_id} {type(inf_id)}')
            weights_m_double_array[start_id + inf_id] = weight
    return weights_m_double_array


def set_skin_cluster_weights(geometry: str, skin_cluster: str,
                             influences: list,
                             weights_dict: Dict[int, Dict[int, float]]):
    check_type(geometry, str, 'geometry')
    check_type(skin_cluster, str, 'skin_cluster')
    check_type(influences, list, 'influences')
    check_type(weights_dict, dict, 'weights_dict')

    LOGGER.info(f'Setting skinCluster: {skin_cluster} weights...')
    print_list(influences, 'influences')

    # number of vertices as an int
    vertices_amount = cmds.polyEvaluate(geometry, vertex=True)

    # the components must be done in order
    comp_ids = sorted(weights_dict)

    # you'll need to know the total number of influences in the cluster
    reorder_dict = {}
    if influences:
        sc_influences = cmds.skinCluster(skin_cluster, q=True, influence=True)
        errors, report = check_list_items_order(influences, sc_influences)
        if errors:
            get_list_as_string(errors)
            LOGGER.error('Some errors occurred with influences order. Using '
                         'reorder_dict')
            print_dict(reorder_dict, 'reorder_dict')
            reorder_dict = _get_index_dict(influences, sc_influences)
            # raise InfluenceOrderError(errors)
        else:
            LOGGER.info('Provided influences\' order is correct.')
    else:
        LOGGER.warning('Implementation works best if influences are '
                       'provided through the influences argument.')
        influences = cmds.skinCluster(skin_cluster, query=True, inf=True)

    inf_count = len(influences)

    influences_m_int_array = _get_influences_m_int_array(influences)
    LOGGER.info(f'influences_m_int_array: {influences_m_int_array}')
    print_dict(reorder_dict, 'reorder_dict')
    if reorder_dict:
        influences_m_int_array = om.MIntArray(list(reorder_dict.values()))
    LOGGER.info(f'influences_m_int_array (after reorder): '
                f'{influences_m_int_array}')

    weights_m_double_array = _get_weights_m_double_array(comp_ids,
                                                         inf_count,
                                                         weights_dict)
    m_selection_list = om.MSelectionList()
    m_selection_list.add(geometry)
    m_selection_list.add(skin_cluster)

    geometry_m_dag_path = m_selection_list.getDagPath(0)
    skin_cluster_m_object = m_selection_list.getDependNode(1)
    skin_cluster_mfn = omAnim.MFnSkinCluster(skin_cluster_m_object)

    comp_ids = [c for c in range(vertices_amount)]
    single_fn = om.MFnSingleIndexedComponent()
    components_m_object = single_fn.create(om.MFn.kMeshVertComponent)
    single_fn.addElements(comp_ids)
    skin_cluster_mfn.setWeights(geometry_m_dag_path,
                                components_m_object,
                                influences_m_int_array,
                                weights_m_double_array,
                                normalize=True)


def set_skin_cluster_weights_faster(item: object, influences: list,
                                    vertices_weights: list,
                                    skin_cluster: object):
    """
    Set skinCluster weights using OpenMaya api 2.0
    Credits: Ben Morgan
    Source: https://benmorgan.artstation.com/blog/72rD/maya-python-api-getting-setting-skin-weights

    Returns:

    """
    # storing original selection in a MSelectionList object so that we can
    # reset the selection to that at the very end. This helps keep the user's
    # workflow (generally mine) less interrupted by constant object/component
    # level switching.
    original_sel = om.MSelectionList()
    om.MGlobal.getActiveSelectionList(original_sel)


    # handy maya.cmds function to quickly convert our selections to vertices.
    cmds.select(cmds.polyListComponentConversion(toVertex=True))
    # get the selected mesh and components
    sel = om.MSelectionList()
    om.MGlobal.getActiveSelectionList(sel)

    # If there isn't anything selected, I get out of the function.
    if not sel.length():
        return

    # Otherwise I get the MDagPath object of the selection as well as any
    # components on it that are currently selected.
    selected_components = om.MObject()
    dag = om.MDagPath()
    sel.getDagPath(0, dag, selected_components)

    dag.extendToShape()

    # check to see if the apiType of its shape node is 296, which is the type
    # for polygonal meshes. This iterator isn't designed for anything except
    # skinClusters on polygons
    if dag.apiType() != 296:
        om.MGlobal.displayError("Selection must be a polygon mesh.")
        return
