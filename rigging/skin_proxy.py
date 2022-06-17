# import maya.cmds
import pymel.core as pm
from smks_core.logging import LOGGER, SPACE
from smks_core.utils.maya import decorators
from smks_core.utils.maya import joints
from smks_core.utils.maya import naming as maya_name
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION
from . import create


def create_proxy_curve_item(item, base_shape, main_axis, core_name,
                            naming_convention=DEFAULT_NAMING_CONVENTION):
    # matrix = pm.xform(item, q=True, ws=True, matrix=True)
    # radius = pm.getAttr('{}.radius'.format(item))

    curve_item = create.preset_curve(
        core_name=core_name,
        matrix=pm.xform(item, q=True, ws=True, matrix=True),
        naming_convention=naming_convention,
        # parent=None,
        # side=None,
        scale=[item.radius.get() * .5] * 3,
        shape_direction=main_axis,
        shape_preset=base_shape,
        # transform_type=DEFAULT_TRANSFORM_TYPE
        # shape_preset=base_shape,
        # shape_direction=main_axis,
        # scale=[radius * .5] * 3,
        # name=name,
    )
    LOGGER.info('curve_item: {}'.format(curve_item))
    # pm.xform(curve_item, ws=True, matrix=matrix)

    # check shapes
    shapes = pm.listRelatives(curve_item, c=True, shapes=True)
    if not shapes:
        raise RuntimeError('curve_item {} has no shape'.format(curve_item))
    for shape in shapes:
        if pm.objectType(shape) != 'nurbsCurve':
            raise RuntimeError(
                "curve_item's shape '{}' is not of type nurbsCurve".format(
                    shape))

    return curve_item


def check_curve_items(curve_items):
    if not curve_items:
        raise RuntimeError('No curve items.')
    if len(curve_items) < 2:
        raise RuntimeError('No enough curve items.')
    return True


@decorators.undoable
def create_skin_proxy(
        items, base_shape='Square', pre_inter=0, post_inter=0,
        name='skin_proxy', main_axis=None):

    skin_proxy = ''
    parents = []
    reparented_items = list(items)

    if not main_axis:
        # Get main item/chain's axis
        LOGGER.info(
            "Getting smart_main_axis from '{}' to '{}'..."
            .format(reparented_items[1], reparented_items[0]))
        main_axis = joints.get_smart_main_axis(
            reparented_items[0], reparented_items[1])
        LOGGER.info('main_axis: {}'.format(main_axis))

    # Check if queried base_shape is valid
    if base_shape not in ('Circle', 'Square'):
        LOGGER.error('base_shape "{}" is not valid.'.format(base_shape))
        return skin_proxy

    # Get base_name
    base_name = maya_name.get_base_name(items[0]) if not name else str(name)

    # Create a curve for each item
    curve_items = []
    proxy_base_name = '{}_skin_proxy'.format(base_name)
    proxy_build_name = '{}_build'.format(proxy_base_name)
    build_grp = pm.createNode(
        'transform', name='_'.join((proxy_build_name, 'grp')))

    for item in reparented_items:
        sign = 1
        name = '_'.join((proxy_build_name, 'crv'))

        # Pre Inter -------------------------------------------------------
        if pre_inter:
            sign = -1
            pre_name = '_'.join((proxy_build_name, 'crv'))
            curve_item = create_proxy_curve_item(
                item, base_shape, main_axis, pre_name)
            LOGGER.debug(
                '{}Pre inter curve_item: {}'.format(SPACE * 3, curve_item))
            curve_items.append(curve_item)
            pm.move(
                main_axis[0] * pre_inter * sign,
                main_axis[1] * pre_inter * sign,
                main_axis[2] * pre_inter * sign,
                curve_item, objectSpace=True,
                relative=True)

        # Main Crv --------------------------------------------------------
        curve_item = create_proxy_curve_item(
            item, base_shape, main_axis, name)
        LOGGER.debug(
            '{}Main Crv curve_item: {}'.format(SPACE * 3, curve_item))
        curve_items.append(curve_item)

        # Post Inter-------------------------------------------------------
        if post_inter:
            sign = 1
            post_name = '{}_crv'.format(proxy_build_name)
            curve_item = create_proxy_curve_item(
                item, base_shape, main_axis, post_name)
            LOGGER.debug(
                '{}Post inter curve_item: {}'.format(
                    SPACE * 3, curve_item))
            curve_items.append(curve_item)
            pm.move(
                main_axis[0] * post_inter * sign,
                main_axis[1] * post_inter * sign,
                main_axis[2] * post_inter * sign,
                curve_item, objectSpace=True,
                relative=True)

    LOGGER.debug('curve_items: {}'.format(curve_items))
    if not check_curve_items(curve_items):
        raise RuntimeError('Something went wrong during curve_items creation.')

    pm.parent(curve_items, build_grp)

    # Create loft item skin_proxy
    # pm.nurbsToPolygonsPref()
    nodes = pm.loft(
        curve_items,
        degree=1,
        sectionSpans=1,
        polygon=1,
        autoReverse=True,
        reverseSurfaceNormals=False,
        n=proxy_base_name)
    skin_proxy = nodes[0]
    LOGGER.debug('{}nodes: {}'.format(SPACE * 2, nodes))
    nurbsTessellate = ''
    for node in nodes:
        if pm.objectType(node) == 'loft':
            connections = pm.listConnections(node.outputSurface)
            for connection in connections:
                if pm.objectType(connection) == 'nurbsTessellate':
                    nurbsTessellate = connection
                    pm.setAttr('{}.format'.format(nurbsTessellate), 3)

    LOGGER.debug(' ')
    for item, parent in zip(reparented_items, parents):
        LOGGER.debug(
            "{}Parenting '{}' to '{}'...".format(SPACE * 2, item, parent))
        pm.parent(item, parent)

    pm.select(cl=True)
    pm.skinCluster(items, skin_proxy, tsb=True, maximumInfluences=1)
    return skin_proxy, build_grp
