import maya.cmds
import logging
from supa.tools.lib.py_tools.maya import joints, name as maya_name
from . import create


SPACE = ' ' * 4


def create_proxy_curve_item(item, base_shape, main_axis, name):
    matrix = maya.cmds.xform(item, q=True, ws=True, matrix=True)
    radius = maya.cmds.getAttr('{}.radius'.format(item))
    curve_item = create.create_preset_curve(
        shape_preset=base_shape,
        shape_direction=main_axis,
        scale=[radius * .5] * 3,
        name=name,
    )
    logging.info('curve_item: {}'.format(curve_item))
    maya.cmds.xform(curve_item, ws=True, matrix=matrix)

    # check shapes
    shapes = maya.cmds.listRelatives(curve_item, c=True, shapes=True)
    if not shapes:
        raise RuntimeError('curve_item {} has no shape'.format(curve_item))
    for shape in shapes:
        if maya.cmds.objectType(shape) != 'nurbsCurve':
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


def create_skin_proxy(
        items, base_shape='Square', pre_inter=0, post_inter=0,
        name='skin_proxy', main_axis=None):

    maya.cmds.undoInfo(openChunk=True)
    try:
        skin_proxy = ''
        parents = []
        reparented_items = list(items)

        if not main_axis:
            # Get main item/chain's axis
            logging.info(
                "Getting smart_main_axis from '{}' to '{}'..."
                .format(reparented_items[1], reparented_items[0]))
            main_axis = joints.get_smart_main_axis(
                reparented_items[0], reparented_items[1])
            logging.info('main_axis: {}'.format(main_axis))

        # Check if queried base_shape is valid
        if base_shape not in ('Circle', 'Square'):
            logging.error('base_shape "{}" is not valid.'.format(base_shape))
            return skin_proxy

        # Get base_name
        base_name = ''
        if not name:
            base_name = maya_name.get_base_name(items[0])
        else:
            base_name = str(name)

        # Create a curve for each item
        curve_items = []
        proxy_base_name = '{}_skin_proxy'.format(base_name)
        proxy_build_name = '{}_build'.format(proxy_base_name)
        build_grp = maya.cmds.createNode(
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
                logging.debug(
                    '{}Pre inter curve_item: {}'.format(SPACE * 3, curve_item))
                curve_items.append(curve_item)
                maya.cmds.move(
                    main_axis[0] * pre_inter * sign,
                    main_axis[1] * pre_inter * sign,
                    main_axis[2] * pre_inter * sign,
                    curve_item, objectSpace=True,
                    relative=True)

            # Main Crv --------------------------------------------------------
            curve_item = create_proxy_curve_item(
                item, base_shape, main_axis, name)
            logging.debug(
                '{}Main Crv curve_item: {}'.format(SPACE * 3, curve_item))
            curve_items.append(curve_item)

            # Post Inter-------------------------------------------------------
            if post_inter:
                sign = 1
                post_name = '{}_crv'.format(proxy_build_name)
                curve_item = create_proxy_curve_item(
                    item, base_shape, main_axis, post_name)
                logging.debug(
                    '{}Post inter curve_item: {}'.format(
                        SPACE * 3, curve_item))
                curve_items.append(curve_item)
                maya.cmds.move(
                    main_axis[0] * post_inter * sign,
                    main_axis[1] * post_inter * sign,
                    main_axis[2] * post_inter * sign,
                    curve_item, objectSpace=True,
                    relative=True)

        logging.debug('curve_items: {}'.format(curve_items))
        if not check_curve_items(curve_items):
            raise RuntimeError(
                'Something went wrong during curve_items creation.')

        maya.cmds.parent(curve_items, build_grp)

        # Create loft item skin_proxy
        # maya.cmds.nurbsToPolygonsPref()
        nodes = maya.cmds.loft(
            curve_items,
            degree=1,
            sectionSpans=1,
            polygon=1,
            autoReverse=True,
            reverseSurfaceNormals=False,
            n=proxy_base_name)
        skin_proxy = nodes[0]
        logging.debug('{}nodes: {}'.format(SPACE * 2, nodes))
        nurbsTessellate = ''
        for node in nodes:
            if maya.cmds.objectType(node) == 'loft':
                connections = maya.cmds.listConnections(
                    '.'.join([node, 'outputSurface']))
                for connection in connections:
                    if maya.cmds.objectType(connection) == 'nurbsTessellate':
                        nurbsTessellate = connection
                        maya.cmds.setAttr(
                            '.'.join([nurbsTessellate, 'format']), 3)

        logging.debug(' ')
        for item, parent in zip(reparented_items, parents):
            logging.debug(
                "{}Parenting '{}' to '{}'...".format(SPACE * 2, item, parent))
            try:
                maya.cmds.parent(item, parent)
            except Exception:
                print Exception

        maya.cmds.select(cl=True)
        maya.cmds.skinCluster(items, skin_proxy, tsb=True, maximumInfluences=1)
    finally:
        maya.cmds.undoInfo(closeChunk=True)

    return skin_proxy, build_grp
