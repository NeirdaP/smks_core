from maya import cmds

from .rivet_utils import create_rivet


def get_closest_face(ref_item, geometry):
    if cmds.objExists(ref_item) == 0:
        raise NameError("Given ref_item '{}' does not exist".format(ref_item))

    locator = cmds.spaceLocator(name='{}_tmp_loc'.format(ref_item))
    cmds.parentConstraint(ref_item, locator)
    locator_shape = cmds.listRelatives(locator, s=True)[0]

    poly_mesh_shape = cmds.listRelatives(geometry, s=True)[0]

    closest_point_node = cmds.createNode('closestPointOnMesh')

    cmds.connectAttr(
        '{}.worldPosition[0]'.format(locator_shape),
        '{}.inPosition'.format(closest_point_node)
    )
    cmds.connectAttr(
        '{}.worldMesh[0]'.format(poly_mesh_shape),
        '{}.inMesh'.format(closest_point_node)
    )

    face_index = cmds.getAttr(
        '{}.closestFaceIndex'.format(closest_point_node)
    )

    face = '{}.f[{}]'.format(geometry, face_index)

    cmds.delete(locator, closest_point_node)

    return face

    cmds.select(face, replace=True)

    logger.debug(cmds.xform(face, q=True, ws=True, t=True))


def get_closest_edges(ref_item, geometry):
    face = get_closest_face(ref_item, geometry)

    # vertices_collapsed = cmds.polyListComponentConversion(
    #     face, fromFace=True, toVertex=True
    # )
    # vertices = cmds.ls(vertices_collapsed, fl=True)
    # logger.debug( 'vertices: {}'.format(vertices)

    edges_collapsed = cmds.polyListComponentConversion(
        face, fromFace=True, toEdge=True
    )
    edges = cmds.ls(edges_collapsed, fl=True)

    closest_edges = []
    used_vertices = []
    for edge in edges:
        vertices_collapsed = cmds.polyListComponentConversion(
            edge, fromEdge=True, toVertex=True)
        vertex1, vertex2 = cmds.ls(vertices_collapsed, fl=True)
        if vertex1 not in used_vertices and vertex2 not in used_vertices:
            used_vertices.extend([vertex1, vertex2])
            closest_edges.append(edge)
    cmds.select(closest_edges, replace=True)
    return closest_edges


def create_closest_rivet(ref_item, geometry, auto_parent=False):
    if cmds.objExists(ref_item) == 0:
        raise NameError(f"Given ref_item '{ref_item}' does not exist")

    if cmds.objExists(geometry) == 0:
        raise NameError(f"Given geometry '{geometry}' does not exist")

    closest_edges = get_closest_edges(ref_item, geometry)

    new_rivet = create_rivet(closest_edges, f'{ref_item}_rivet')

    auto_parent = True  # tmp
    if auto_parent:
        cmds.parent(ref_item, new_rivet)
