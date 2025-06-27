from smks_core.src.logging.singletons import LOGGER
import pymel.core as pm


def convert_poly_to_subdiv(poly_transform):
    shapes = pm.listRelatives(poly_transform, s=True)
    if not shapes:
        raise RuntimeError("Given poly_transform has no shape.")

    print((
        "Converting poly_transform '{}' to subdiv(s)..."
        .format(poly_transform)
    ))
    subdivs = []
    for shape in shapes:
        subdiv = pm.polyToSubdiv(
            shape, ap=0, ch=False, aut=True, maxPolyCount=15,
            maxEdgesPerVert=12
        )
        print(subdiv)
        subdivs.extend(subdiv)

    print("subdivs: '{}'".format(subdivs))
    return subdivs


def convert_subdiv_to_nurbs(subdiv):
    if pm.objExists(subdiv) == 0:
        raise NameError("Given subdiv doesn't exist.")

    nurbs = pm.subdToNurbs(subdiv, ch=False, aut=True, ot=0)
    print(nurbs)
    return nurbs


def convert_poly_to_nurbs(poly_transform):
    subdivs = convert_poly_to_subdiv(poly_transform)

    nurbs_surfaces = []
    for subdiv in subdivs:
        nurbs_surface = convert_subdiv_to_nurbs(subdiv)
        nurbs_surfaces.extend(nurbs_surface)
        print("nurbs_surface: {}".format(nurbs_surface))

    print("nurbs_surfaces: {}".format(nurbs_surfaces))
    return nurbs_surfaces


def convert_nurbs_to_poly(nurbs, name=None):
    LOGGER.debug('Converting nurbs geometry {} to polygon...'.format(nurbs))
    poly, nurbs_tesselate_node = pm.nurbsToPoly(
        nurbs, mnd=True, constructionHistory=True, format=3, polygonType=1,
        name='{}_poly_geo'.format(nurbs) if not name else name)
    LOGGER.debug('poly: {}'.format(poly))
    LOGGER.debug('nurbs_tesselate_node: {}'.format(nurbs_tesselate_node))
    return pm.PyNode(poly)
