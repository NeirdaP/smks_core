import logging
import maya.cmds
from supa.tools.lib.py_tools.rigging import rivet

# reload(rivet)

SPACE = ' ' * 4


def get_closest_face(ref_item, geometry):
    logger = logging.getLogger('get_closest_face')
    logger.setLevel(logging.INFO)

    if maya.cmds.objExists(ref_item) == 0:
        raise NameError("Given ref_item '{}' does not exist".format(ref_item))

    locator = maya.cmds.spaceLocator(name='{}_tmp_loc'.format(ref_item))
    maya.cmds.parentConstraint(ref_item, locator)
    locator_shape = maya.cmds.listRelatives(locator, s=True)[0]

    poly_mesh_shape = maya.cmds.listRelatives(geometry, s=True)[0]

    closest_point_node = maya.cmds.createNode('closestPointOnMesh')

    maya.cmds.connectAttr(
        '{}.worldPosition[0]'.format(locator_shape),
        '{}.inPosition'.format(closest_point_node)
    )
    maya.cmds.connectAttr(
        '{}.worldMesh[0]'.format(poly_mesh_shape),
        '{}.inMesh'.format(closest_point_node)
    )

    face_index = maya.cmds.getAttr(
        '{}.closestFaceIndex'.format(closest_point_node)
    )

    face = '{}.f[{}]'.format(geometry, face_index)
    logger.debug('face: {}'.format(face))

    maya.cmds.delete(locator, closest_point_node)

    return face

    maya.cmds.select(face, replace=True)

    logger.debug(maya.cmds.xform(face, q=True, ws=True, t=True))


def get_closest_edges(ref_item, geometry):
    logger = logging.getLogger('get_closest_edges')
    logger.setLevel(logging.INFO)

    face = get_closest_face(ref_item, geometry)

    # vertices_collapsed = maya.cmds.polyListComponentConversion(
    #     face, fromFace=True, toVertex=True
    # )
    # vertices = maya.cmds.ls(vertices_collapsed, fl=True)
    # logger.debug( 'vertices: {}'.format(vertices)

    edges_collapsed = maya.cmds.polyListComponentConversion(
        face, fromFace=True, toEdge=True
    )
    edges = maya.cmds.ls(edges_collapsed, fl=True)
    logger.debug('edges: {}'.format(edges))

    closest_edges = []
    used_vertices = []
    for edge in edges:
        logger.debug('{}edge: {}'.format(edge))
        vertices_collapsed = maya.cmds.polyListComponentConversion(
            edge, fromEdge=True, toVertex=True
        )
        vertex1, vertex2 = maya.cmds.ls(vertices_collapsed, fl=True)
        logger.debug('{}vertex1: {}'.format(SPACE * 2, vertex1))
        logger.debug('{}vertex2: {}'.format(SPACE * 2, vertex2))
        logger.debug('{}used_vertices: {}'.format(SPACE * 2, used_vertices))
        if vertex1 not in used_vertices and vertex2 not in used_vertices:
            logger.debug(
                '{}vertices are not yet in used_vertices.'.format(SPACE * 3))
            used_vertices.extend([vertex1, vertex2])
            closest_edges.append(edge)

        logger.debug('')

    logger.debug('closest_edges: {}'.format(closest_edges))
    maya.cmds.select(closest_edges, replace=True)
    return closest_edges


def create_closest_rivet(ref_item, geometry, auto_parent=False):
    if maya.cmds.objExists(ref_item) == 0:
        raise NameError("Given ref_item '{}' does not exist".format(ref_item))

    if maya.cmds.objExists(geometry) == 0:
        raise NameError("Given geometry '{}' does not exist".format(geometry))

    print 'ref_item: {}'.format(ref_item)
    print "Getting closest edges..."
    closest_edges = get_closest_edges(ref_item, geometry)

    print "Creating rivet..."
    new_rivet = rivet.create(
        closest_edges, '{}_rivet'.format(ref_item)
    )

    auto_parent = True  # tmp
    if auto_parent:
        print (
            "Auto Parenting ref_item '{}' to rivet '{}'..."
            .format(ref_item, rivet)
        )
        maya.cmds.parent(ref_item, new_rivet)
