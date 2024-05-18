from maya.api import (OpenMaya as om, OpenMayaAnim as omAnim)
from maya import cmds, mel

from smks_core.logging import LOGGER
from smks_core.python.dicts import print_dict
from smks_core.python.time import measure_elapsed_time


@measure_elapsed_time
def get_skin_cluster_weights(geometry: str, skin_cluster: str) -> dict:
    """
    Assuming you have a skinned geometry, then you can just run this code
    just basic code to get the needed shape/skin/component variables, mostly
    here for reference
    Credits: Tyler Thornock
    Source: https://www.charactersetup.com/tutorials/query_skin_weights.html
    Args:
        geometry:
        skin_cluster:

    Returns:

    """
    assert isinstance(geometry, str), (f'Expected geometry of type str, '
                                       f'got: {geometry} of type: '
                                       f'{type(geometry)}.')
    assert isinstance(skin_cluster, str), (f'Expected skin_cluster of type '
                                           f'str, got: {skin_cluster} of '
                                           f'type: {type(skin_cluster)}.')
    if not skin_cluster:
        skin_cluster = mel.eval(f'findRelatedSkinCluster "{geometry}"')


    # number of vertices as an int
    LOGGER.info(f'geometry: {geometry}')
    # cmds.select(clear=True)
    vertices_amount = cmds.polyEvaluate(geometry, vertex=True)

    m_selection_list = om.MSelectionList()
    m_selection_list.add(geometry)
    m_selection_list.add(skin_cluster)

    # get the geometry MDagPath using the MSelectionList.getDagPath method
    geometry_m_dag_path = m_selection_list.getDagPath(0)

    # get the skinCluster MObject using MSelectionList.getDependNode method
    skin_cluster_m_object = m_selection_list.getDependNode(1)

    skin_fn = omAnim.MFnSkinCluster(skin_cluster_m_object)

    # NOTE: this supports querying specific components, you do not have to do
    # them all
    comp_ids = [c for c in range(vertices_amount)]
    single_fn = om.MFnSingleIndexedComponent()
    shape_comp = single_fn.create(om.MFn.kMeshVertComponent)
    single_fn.addElements(comp_ids)

    # quickly get all weights for all comps and influences as a gigantic flat
    # list
    flat_weights, inf_count = skin_fn.getWeights(geometry_m_dag_path,
                                                 shape_comp)

    # get the plugs we will use to index into the flat weights to ignore the
    # bazillion zero values
    weight_plug = skin_fn.findPlug('weights', False)
    list_plug = skin_fn.findPlug('weightList', False).attribute()

    # removed influences can mess with the inf indexing so build a mapping
    inf_dags = skin_fn.influenceObjects()
    inf_count = len(inf_dags)
    sparse_map = {skin_fn.indexForInfluenceObject(inf_dag): i
                  for i, inf_dag in enumerate(inf_dags)}

    # now store into a dictionary where {comp_id: {inf_id: weight}}
    skin_weights = {}
    for c, comp_id in enumerate(comp_ids):
        weight_plug.selectAncestorLogicalIndex(comp_id, list_plug)
        valid_ids = weight_plug.getExistingArrayAttributeIndices()

        # sometimes removed influences can give false positives, so ignore
        valid_ids = set(valid_ids) & sparse_map.keys()

        # now build up the inf weights
        comp_weights = {}
        flat_index = c * inf_count
        for valid_id in valid_ids:
            inf_index = sparse_map[valid_id]
            assert isinstance (inf_index, int), ('Expected inf_index of type '
                                                 f'int, got: {inf_index} of '
                                                 f'type: {type(inf_index)}')
            comp_weights[inf_index] = flat_weights[flat_index + inf_index]

        # finally store into main dict
        skin_weights[comp_id] = comp_weights

    print_dict(skin_weights, 'skin_weights')
    return skin_weights
