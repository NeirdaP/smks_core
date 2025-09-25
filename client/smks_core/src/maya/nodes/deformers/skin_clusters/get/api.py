from typing import Dict, Tuple, Union

from maya import cmds, mel
from maya.api.OpenMaya import (MSelectionList, MDagPath, MFn,
                               MFnSingleIndexedComponent, MFnTripleIndexedComponent)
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


def _prepare_geometry(
        geometry: str) -> Tuple[MDagPath, int, Union[int,
                                                        Tuple[int, int, int]]]:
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
    elif geometry_type == 'lattice':
        component_type = MFn.kLatticeComponent
        s_div = cmds.getAttr(f"{geometry}.sDivisions")
        t_div = cmds.getAttr(f"{geometry}.tDivisions")
        u_div = cmds.getAttr(f"{geometry}.uDivisions")
        component_count = (s_div, t_div, u_div)  # return tuple, not int
    else:
        raise ValueError(f"Unsupported geometry type: {geometry_type}")

    return geometry_m_dag_path, component_type, component_count


def _get_single_indexed_components(component_type, component_indices):
    # component_indices = [c for c in range(component_count)]
    # single_fn = MFnSingleIndexedComponent()
    # shape_comp = single_fn.create(component_type)
    # single_fn.addElements(component_indices)

    # Single-indexed: vertices, CVs
    fn = MFnSingleIndexedComponent()
    comp = fn.create(component_type)
    fn.addElements(component_indices)
    return comp


def _get_triple_indexed_components(component_type, component_indices):
    # Triple-indexed: lattice points (s, t, u)
    fn = MFnTripleIndexedComponent()
    comp = fn.create(component_type)
    # Build full index space
    fn.addElements(component_indices)
    return comp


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
    if component_type in (MFn.kMeshVertComponent, MFn.kCurveCVComponent):
        component_indices = [c for c in range(component_count)]
        shape_comp = _get_single_indexed_components(component_type,
                                                    component_indices)
    elif component_type == MFn.kLatticeComponent:
        s_div, t_div, u_div = component_count  # needs tuple instead of int
        component_indices = []
        for s in range(s_div):
            for t in range(t_div):
                for u in range(u_div):
                    flat_id = (s * t_div * u_div) + (t * u_div) + u
                    component_indices.append(flat_id)
        shape_comp = _get_triple_indexed_components(component_type,
                                                    [(s, t, u) for s in
                                                     range(s_div) for t in
                                                     range(t_div) for u in
                                                     range(u_div)])
    else:
        raise RuntimeError(f"Unsupported component type for component "
                           f"creation: {component_type}")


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
