from typing import List, Tuple

from maya.api.OpenMaya import (MGlobal, MFn, MItMeshVertex, MItMeshEdge,
                               MItMeshPolygon, MFnSingleIndexedComponent)


def get_selection_to_vertex_indices() -> List[Tuple[str, List[int]]]:
    """
    Retrieves vertex indices from the current selection in Maya.

    Returns:
        A list of tuples where each tuple contains:
            - The name of the selected mesh.
            - A sorted list of vertex indices.
    """
    # Get the current selection
    selection_list = MGlobal.getActiveSelectionList()

    mesh_vertices = []

    # Iterate through the selection
    for i in range(selection_list.length()):
        dag_path, component = selection_list.getComponent(i)
        vertex_indices = set()
        # Ensure the selection refers to a shape node
        if component.isNull():
            try:
                dag_path.extendToShape()
            except RuntimeError:
                # Skip if it cannot extend to a shape
                continue
        # Check if the shape is a mesh
        if dag_path.node().hasFn(MFn.kMesh):
            if component.hasFn(MFn.kMeshVertComponent):  # Selected Vertices
                fn_component = MFnSingleIndexedComponent(component)
                vertex_indices.update(fn_component.getElements())
            elif component.hasFn(MFn.kMeshEdgeComponent):  # Selected edges
                edge_iter = MItMeshEdge(dag_path, component)
                while not edge_iter.isDone():
                    vertex_indices.update([edge_iter.vertexId(0),
                                           edge_iter.vertexId(1)])
                    edge_iter.next()
            elif component.hasFn(MFn.kMeshPolygonComponent):  # Selected faces
                poly_iter = MItMeshPolygon(dag_path, component)
                while not poly_iter.isDone():
                    vertex_list = poly_iter.getVertices()
                    vertex_indices.update(vertex_list)
                    poly_iter.next()

            else:  # If no components are selected, use all vertices
                vertex_iter = MItMeshVertex(dag_path)
                while not vertex_iter.isDone():
                    vertex_indices.add(vertex_iter.index())
                    vertex_iter.next()
        # Store mesh data
        mesh_data = dag_path.fullPathName(), sorted(vertex_indices)
        mesh_vertices.append(mesh_data)

    return mesh_vertices


def selection_to_vertex_names() -> List[str]:
    for mesh_name, vertex_indices in get_selection_to_vertex_indices():
        return [f'{mesh_name}.vtx[{i}]' for i in vertex_indices]
