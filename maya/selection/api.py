from typing import List, Tuple

from maya.api.OpenMaya import (MSelectionList, MGlobal, MDagPath, MObject, MFn,
                               MItMeshVertex, MItMeshEdge, MItMeshPolygon,
                               MIntArray)


def get_selection_to_vertex_indices() -> List[Tuple[str, List[int]]]:
    """

    Returns:
        A sorted list of vertex indices [0, 3, 24, 35, ...]
    """
    # Get the current selection
    selection_list = MSelectionList()
    MGlobal.getActiveSelectionList(selection_list)

    mesh_vertices = []

    # Iterate through the selection
    for i in range(selection_list.length()):
        dag_path = MDagPath()
        component = MObject()

        vertex_indices = set()

        try:
            selection_list.getDagPath(i, dag_path, component)
        except RuntimeError:
            # Skip invalid selections
            continue

        # Ensure the selection refers to a shape
        if component.isNull():
            try:
                dag_path.extendToShape()
            except RuntimeError:
                # Skip if it cannot extend to a shape
                continue

        if dag_path.node().hasFn(MFn.kMesh):  # if the shape is a mesh
            if not component.isNull():  # get components
                if component.hasFn(MFn.kMeshVertComponent):  # Vertices
                    # Use MItMeshVertex on vertices
                    vertex_iter = MItMeshVertex(dag_path, component)
                    while not vertex_iter.isDone():
                        # Get the vertices
                        vertex_indices.add(vertex_iter.index())
                        vertex_iter.next()
                elif component.hasFn(MFn.kMeshEdgeComponent):  # Edges
                    # Use MItMeshEdge to extract vertices from edges
                    edge_iter = MItMeshEdge(dag_path, component)
                    while not edge_iter.isDone():
                        # Get the vertices for the edge
                        vertex_indices.add(edge_iter.index(0))
                        vertex_indices.add(edge_iter.index(1))
                        edge_iter.next()
                elif component.hasFn(MFn.kMeshPolygonComponent):  # Faces
                    # Use MItMeshPolygon to extract vertices from faces
                    poly_iter = MItMeshPolygon(dag_path, component)
                    while not poly_iter.isDone():
                        # Get the vertices for the face
                        vertex_list = MIntArray()
                        poly_iter.getVertices(vertex_list)
                        vertex_indices.update(vertex_list)
                        poly_iter.next()
            else:  # get vertices from transform
                # If the whole mesh is selected, get all vertices
                vertex_iter = MItMeshVertex(dag_path)
                while not vertex_iter.isDone():
                    vertex_indices.add(vertex_iter.index())
                    vertex_iter.next()

        # store mesh data into a tuple such as: ('mesh_name', List[vtx_id])
        mesh_data = dag_path.fullPathName(), sorted(vertex_indices)
        mesh_vertices.append(mesh_data)

    # Remove duplicates and return sorted vertex indices
    return mesh_vertices


def selection_to_vertex_names() -> List[str]:
    for mesh_name, vertex_indices in get_selection_to_vertex_indices():
        return [f'{mesh_name}.vtx[{i}]' for i in vertex_indices]
