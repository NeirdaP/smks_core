from smks_core.utils.python import logging_tools
# import maya.cmds as mc
import pymel.core as pm

LOGGER = logging_tools.get_smks_core_logger()


def convert_poly_to_subdiv(poly_transform):
    shapes = pm.listRelatives(poly_transform, s=True)
    if not shapes:
        raise RuntimeError("Given poly_transform has no shape.")

    print (
        "Converting poly_transform '{}' to subdiv(s)..."
        .format(poly_transform)
    )
    subdivs = []
    for shape in shapes:
        subdiv = pm.polyToSubdiv(
            shape, ap=0, ch=False, aut=True, maxPolyCount=15,
            maxEdgesPerVert=12
        )
        print subdiv
        subdivs.extend(subdiv)

    print "subdivs: '{}'".format(subdivs)
    return subdivs


def convert_subdiv_to_nurbs(subdiv):
    if pm.objExists(subdiv) == 0:
        raise NameError("Given subdiv doesn't exist.")

    nurbs = pm.subdToNurbs(subdiv, ch=False, aut=True, ot=0)
    print nurbs
    return nurbs


def convert_poly_to_nurbs(poly_transform):
    subdivs = convert_poly_to_subdiv(poly_transform)

    nurbs_surfaces = []
    for subdiv in subdivs:
        nurbs_surface = convert_subdiv_to_nurbs(subdiv)
        nurbs_surfaces.extend(nurbs_surface)
        print "nurbs_surface: {}".format(nurbs_surface)

    print "nurbs_surfaces: {}".format(nurbs_surfaces)
    return nurbs_surfaces


def get_poly_intersect_curve(poly1, poly2):
    if pm.objExists(poly1) == 0:
        raise NameError("Given poly1 '{}' doesn't exist.".format(poly1))
    if pm.objExists(poly2) == 0:
        raise NameError("Given poly1 '{}' doesn't exist.".format(poly2))

    nurbs_surfaces1 = convert_poly_to_nurbs(poly1)
    nurbs_surfaces2 = convert_poly_to_nurbs(poly2)

    print "nurbs_surfaces1: {}".format(nurbs_surfaces1)
    print "nurbs_surfaces2: {}".format(nurbs_surfaces2)

    for nurbs_surf1, nurbs_surf2 in zip(nurbs_surfaces1, nurbs_surfaces2):
        print "nurbs_surf1: {}".format(nurbs_surf1)
        print "nurbs_surf2: {}".format(nurbs_surf2)
        intersect_surface_node = pm.createNode('intersectSurface')

        # subdToNurbsShape1_Shape10.worldSpace[0] intersectSurface1.inputSurface1
        for couple in [(nurbs_surf1, nurbs_surf2)]:
            pass
        attr1 = '{}.worldSpace[0]'.format(nurbs_surf1)
        attr2 = '{}.inputSurface1'.format(intersect_surface_node)
        pm.connectAttr(intersect_surface_node.input_surface1)

    intersect_curve = ''
    print "intersect_curve: {}".format(intersect_curve)


def convert_nurbs_to_poly(nurbs, name=None):
    LOGGER.debug('Converting nurbs geometry {} to polygon...'.format(nurbs))
    poly, nurbs_tesselate_node = pm.nurbsToPoly(
        nurbs, mnd=True, constructionHistory=True, format=3, polygonType=1,
        name='{}_poly_geo'.format(nurbs) if not name else name)
    LOGGER.debug('poly: {}'.format(poly))
    LOGGER.debug('nurbs_tesselate_node: {}'.format(nurbs_tesselate_node))
    return pm.PyNode(poly)
