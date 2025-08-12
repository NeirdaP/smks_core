from typing import Dict

from maya import cmds, mel
from maya.api.OpenMaya import (MSelectionList, MDagPath, MFn,
                               MFnSingleIndexedComponent)
from maya.api.OpenMayaAnim import MFnSkinCluster

from smks_core.src.maya.nodes.dag.shapes.get.cmds import (
    get_shape_from_transform)
from smks_core.src.python.object_types import check_type


def get_skin_cluster_weights(geometry: str, skin_cluster: str = None):
    """
    Gets skin cluster weights for a geometry (mesh or NURBS curve).

    Args:
        geometry: The name of the geometry node.
        skin_cluster: The name of the skin cluster (optional).

    Returns:
        A dictionary where keys are component IDs (vertex or CV indices),
        and values are dictionaries mapping influence IDs to their respective
        weights.
    """
    check_type(geometry, str, 'geometry')

    if not skin_cluster:
        skin_cluster = mel.eval(f'findRelatedSkinCluster "{geometry}"')

    geometry_m_dag_path, component_type, component_count = _prepare_geometry(
            geometry)
    return _extract_skin_cluster_weights(geometry_m_dag_path, component_type,
                                         component_count, skin_cluster)


def _prepare_geometry(geometry: str) -> tuple:
    """
    Identifies the type of geometry (mesh or NURBS curve) and prepares the
    required data for weight extraction.

    Args:
        geometry: The name of the geometry node.

    Returns:
        A tuple containing:
            - geometry_m_dag_path: MDagPath of the geometry.
            - component_type: The type of component (e.g., kMeshVertComponent
             or kCurveCVComponent).
            - component_count: Number of components (vertices or CVs).
    """
    check_type(geometry, str, 'geometry')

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


def _extract_skin_cluster_weights(
        geometry_m_dag_path: MDagPath,
        component_type: MFn,
        component_count: int,
        skin_cluster: str) -> Dict[int, Dict[int, float]]:
    """
    Extracts the skin cluster weights for a given geometry.

    Args:
        geometry_m_dag_path: MDagPath of the geometry.
        component_type: Component type (e.g., kMeshVertComponent or
         kCurveCVComponent).
        component_count: Number of components (vertices or CVs).
        skin_cluster: The name of the skin cluster.

    Returns:
        A dictionary of skin weights.
    """
    check_type(skin_cluster, str, 'skin_cluster')

    m_selection_list = MSelectionList()
    m_selection_list.add(skin_cluster)
    skin_cluster_m_object = m_selection_list.getDependNode(0)

    skin_fn = MFnSkinCluster(skin_cluster_m_object)

    # NOTE: this supports querying specific components, you do not have to do
    # them all
    component_indices = [c for c in range(component_count)]
    single_fn = MFnSingleIndexedComponent()
    shape_comp = single_fn.create(component_type)
    single_fn.addElements(component_indices)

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
    for c, comp_id in enumerate(component_indices):
        weight_plug.selectAncestorLogicalIndex(comp_id, list_plug)
        valid_ids = weight_plug.getExistingArrayAttributeIndices()

        # sometimes removed influences can give false positives, so ignore
        valid_ids = set(valid_ids) & sparse_map.keys()

        # now build up the inf weights
        comp_weights = {}
        flat_index = c * inf_count
        for valid_id in valid_ids:
            inf_index = sparse_map[valid_id]
            check_type(inf_index, int, 'inf_index')
            comp_weights[inf_index] = flat_weights[flat_index + inf_index]

        # finally store into main dict
        skin_weights[comp_id] = comp_weights

    return skin_weights
