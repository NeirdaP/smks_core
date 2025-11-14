import maya.cmds as mc
from smks_core.src.pymel.core.rivet_utils import create_rivet


def get_closest_face(ref_item, geometry):
    if mc.objExists(ref_item) == 0:
        raise NameError("Given ref_item '{}' does not exist".format(ref_item))

    locator = mc.spaceLocator(name='{}_tmp_loc'.format(ref_item))
    mc.parentConstraint(ref_item, locator)
    locator_shape = mc.listRelatives(locator, s=True)[0]

    poly_mesh_shape = mc.listRelatives(geometry, s=True)[0]

    closest_point_node = mc.createNode('closestPointOnMesh')

    mc.connectAttr(
        '{}.worldPosition[0]'.format(locator_shape),
        '{}.inPosition'.format(closest_point_node)
    )
    mc.connectAttr(
        '{}.worldMesh[0]'.format(poly_mesh_shape),
        '{}.inMesh'.format(closest_point_node)
    )

    face_index = mc.getAttr(
        '{}.closestFaceIndex'.format(closest_point_node)
    )

    face = '{}.f[{}]'.format(geometry, face_index)

    mc.delete(locator, closest_point_node)

    return face

    mc.select(face, replace=True)

    logger.debug(mc.xform(face, q=True, ws=True, t=True))


def get_closest_edges(ref_item, geometry):
    face = get_closest_face(ref_item, geometry)

    # vertices_collapsed = mc.polyListComponentConversion(
    #     face, fromFace=True, toVertex=True
    # )
    # vertices = mc.ls(vertices_collapsed, fl=True)
    # logger.debug( 'vertices: {}'.format(vertices)

    edges_collapsed = mc.polyListComponentConversion(
        face, fromFace=True, toEdge=True
    )
    edges = mc.ls(edges_collapsed, fl=True)

    closest_edges = []
    used_vertices = []
    for edge in edges:
        vertices_collapsed = mc.polyListComponentConversion(
            edge, fromEdge=True, toVertex=True)
        vertex1, vertex2 = mc.ls(vertices_collapsed, fl=True)
        if vertex1 not in used_vertices and vertex2 not in used_vertices:
            used_vertices.extend([vertex1, vertex2])
            closest_edges.append(edge)
    mc.select(closest_edges, replace=True)
    return closest_edges


def create_closest_rivet(ref_item, geometry, auto_parent=False):
    if mc.objExists(ref_item) == 0:
        raise NameError(f"Given ref_item '{ref_item}' does not exist")

    if mc.objExists(geometry) == 0:
        raise NameError(f"Given geometry '{geometry}' does not exist")

    closest_edges = get_closest_edges(ref_item, geometry)

    new_rivet = create_rivet(closest_edges, f'{ref_item}_rivet')

    auto_parent = True  # tmp
    if auto_parent:
        mc.parent(ref_item, new_rivet)
