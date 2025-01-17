from typing import List

from maya.api import OpenMaya as om, OpenMayaAnim as omAnim
from maya import cmds

from smks_core.logging import LOGGER
from smks_core.maya.maya_exceptions import InfluenceOrderError
from smks_core.python.lists import check_list_items_order, get_list_as_string
from smks_core.python.object_types import check_type



def _check_influences_order(skin_cluster: str, influences: List[str]):
    sc_influences = cmds.skinCluster(skin_cluster, q=True, influence=True)
    return check_list_items_order(sc_influences, influences)


def set_skin_cluster_weights(geometry: str, skin_cluster: str, influences: list,
                             weights_dict: dict):
    assert isinstance(geometry, str), (f'Expected geometry of type str, '
                                       f'got: {geometry} of type: '
                                       f'{type(geometry)}.')
    assert isinstance(skin_cluster, str), (f'Expected skin_cluster of type '
                                           f'str, got: {skin_cluster} of '
                                           f'type: {type(skin_cluster)}.')

    # number of vertices as an int
    vertices_amount = cmds.polyEvaluate(geometry, vertex=True)

    # the components must be done in order
    comp_ids = sorted(weights_dict)
    check_type(weights_dict, dict, 'weights_dict')

    # you'll need to know the total number of influences in the cluster
    if influences:
        errors, report = _check_influences_order(skin_cluster, influences)
        if errors:
            get_list_as_string(errors)
            raise InfluenceOrderError(errors)
    else:
        LOGGER.warning('Implementation works best if influences are '
                       'provided through the influences argument.')
        influences = cmds.skinCluster(skin_cluster, query=True, inf=True)

    inf_count = len(influences)

    # Define an index MIntArray for all influences.
    influences_m_int_array = om.MIntArray()
    [influences_m_int_array.append(i) for i in range(len(influences))]

    # populate the MDoubleArray entirely with zeroes first, then just update
    # the needed indices
    weights_m_double_array = om.MDoubleArray(len(comp_ids) * inf_count, 0)
    for c, comp_id in enumerate(comp_ids):
        start_id = c * inf_count
        assert isinstance(start_id, int), (f'Expected start_id of type int, '
                                           f'got: {start_id} {type(start_id)}')

        for inf_id, weight in weights_dict[comp_id].items():
            assert isinstance(inf_id, int), (
                f'Expected inf_id of type int, got: {inf_id} {type(inf_id)}')
            weights_m_double_array[start_id + inf_id] = weight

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
