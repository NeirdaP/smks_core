import logging
import maya.cmds as mc
import maya.api.OpenMaya as om
from smks_core.utils.python import math_tools


SPACE = ' ' * 4


def get_distance_between_items(item_a, item_b):
    position_a = mc.xform(item_a, q=True, t=True, ws=True)
    position_b = mc.xform(item_b, q=True, t=True, ws=True)
    return math_tools.get_distance_between_positions(position_a, position_b)


def get_item_position(item):
    if len(mc.ls(item, fl=True)) != 1:
        raise RuntimeError('Pleave provide only a single item')
    return mc.xform(item, q=True, ws=True, t=True)


def get_facing_ratios(item, world_axis):
    world_mat = mc.xform(item, q=True, m=True, ws=True)
    x_axis = om.MVector(world_mat[0:3])
    y_axis = om.MVector(world_mat[4:7])
    z_axis = om.MVector(world_mat[8:11])

    # 1 = straight up, 0 = 90 degrees from up, -1 = straight down
    facing_ratios = []
    for axis in (x_axis, y_axis, z_axis):
        facing_ratios.append(axis * om.MVector(*world_axis))
    return facing_ratios


def get_pivots_center(items, create_loc=False):
    """Returns given item pivots average position."""
    logger = logging.getLogger("smks_core.maya")

    if not items:
        message = 'Please provide items'
        logging.error(message)
        raise RuntimeError(message)

    logger.debug('items:')
    for item in items:
        logger.debug('{}- {}'.format(SPACE, item))

    flatten_items = mc.ls(items, flatten=True)
    positions = []
    logger.debug('flatten_items:')
    for item in flatten_items:
        logger.debug('{}- {}'.format(SPACE, item))
        raw_positions = mc.xform(item, q=True, ws=True, t=True)
        logger.debug('{}raw_positions: {}'.format(SPACE * 2, raw_positions))
        values_amount = len(raw_positions)
        if values_amount % 3:
            raise RuntimeError(
                'Position should be a 3 float list. Found a {} {} {}'
                .format(
                    values_amount,
                    type(raw_positions[0]),
                    type(raw_positions)))
        coordinates_3d = [
            raw_positions[i:i + 3] for i in range(0, len(raw_positions), 3)]
        logger.debug('{}coordinates_3d:'.format(SPACE * 3))
        for position in coordinates_3d:
            logger.debug('{}position: {}'.format(SPACE * 4, position))
            positions.append(position)
    logger.debug('positions:')
    for position in position:
        logger.debug('{}- {}'.format(SPACE, position))

    average_position = math_tools.get_coordinates_average(positions)
    logger.debug('average_position: {}'.format(average_position))
    if create_loc:
        locator = mc.spaceLocator(n='average_position_loc#')[0]
        mc.xform(locator, ws=True, t=average_position)
    return average_position


def get_pivots_size(items):
    '''
    '''
    logger = logging.getLogger("smks_core.maya")

    higher_distance = 0.0
    for item_a, item_b in zip(items, reversed(items)):
        if item_a != item_b:
            logger.debug(
                "{}- item_a: '{}', item_b: '{}'".format(SPACE, item_a, item_b))
            distance = get_distance_between_items(item_a, item_b)
            logger.debug('{}distance: {}'.format(SPACE * 2, distance))

            if distance > higher_distance:
                higher_distance = distance

    logger.debug('{}higher_distance: {}'.format(SPACE, higher_distance))
    return higher_distance


def get_lookat_matrix(
        center,
        aim,
        up,
        aimVector=(1, 0, 0),
        upVector=(0, 1, 0)):
    # matrix = list(lib.IDENTITY)
    logger = logging.getLogger("smks_core.maya")

    nodes = []
    if not aim:
        aim = [c + aimVector[i] for i, c in enumerate(center)]
    logger.debug('aim: {}'.format(aim))

    if not up:
        up = [c + upVector[i] for i, c in enumerate(center)]
    logger.debug('up: {}'.format(up))

    settings = (('center', center), ('aim', aim), ('up', up))
    for name, position in settings:
        node = mc.createNode(
            'transform', name='_'.join(['lookat', name, 'tmp']))
        shape = mc.createNode(
            'locator',
            parent=node,
            name='_'.join(['lookat', name, 'tmp', 'Shape']))
        logger.debug('{}name: {}'.format(SPACE, name))
        logger.debug('{}position: {}'.format(SPACE, position))
        mc.xform(node, ws=True, t=position)
        nodes.append(node)
    center_object, aim_object, up_object = nodes

    mc.aimConstraint(
        aim_object,
        center_object,
        aimVector=aimVector,
        upVector=upVector,
        worldUpType='object',
        worldUpObject=up_object)
    matrix = mc.xform(center_object, q=True, ws=True, matrix=True)

    mc.delete(nodes)

    return matrix


def get_chain_length(items):
    """
    return a float of the sum of the distances between each couple items on the
    given chain.
    """
    length = 0
    for i, item in enumerate(items):
        if i:
            logging.info(
                'getting length between {} and {}'.format(items[i - 1], item))
            segment_length = get_distance_between_items(
                items[i - 1], item)
            logging.info(
                '{}segment_length: {}'.format(SPACE, segment_length))
            length += segment_length
    return length


def as_list(obj):
    if type(obj) in (tuple, list):
        return list(obj)
    return [obj]


def load_plugin(plugin_list):
    if not plugin_list:
        return
    plugin_list = as_list(plugin_list)
    for plugin in plugin_list:
        if not mc.pluginInfo(plugin, q=True, l=True):
            try:
                mc.loadPlugin(plugin, quiet=True)
            except Exception as e:
                print e
                return


def create_matrix_nodes(leader, follower, mo=True, suffix='matrix'):
    load_plugin('matrixNodes')
    master_wim = mc.getAttr(leader + '.wim')

    basename = '_'.join(filter(None, [follower, leader, suffix]))
    mm = mc.createNode('multMatrix', n='{}_mm'.format(basename, suffix))

    if mo:
        follower_m = mc.getAttr(follower + '.wm')
        rp = list(mc.getAttr(follower + '.rp')[0])
        rpt = list(mc.getAttr(follower + '.rpt')[0])
        rp_ofs = [-p - t for p, t in zip(rp, rpt)]

        rp_mat = [1.0, 0.0, 0.0, 0.0,
                  0.0, 1.0, 0.0, 0.0,
                  0.0, 0.0, 1.0, 0.0] + rp + [1.0]
        rp_imat = [1.0, 0.0, 0.0, 0.0,
                   0.0, 1.0, 0.0, 0.0,
                   0.0, 0.0, 1.0, 0.0] + rp_ofs + [1.0]

        mat = list(
            om.MMatrix(rp_mat) * om.MMatrix(follower_m) * om.MMatrix(
                master_wim))
        # Apply compound offset
        mc.setAttr(mm + '.i[0]', *mat, type='matrix')
        # Remove pivot offsets
        mc.setAttr(mm + '.i[3]', *rp_imat, type='matrix')

    # Connect leader world
    mc.connectAttr(leader + '.wm', mm + '.i[{}]'.format(int(mo)), f=1)
    # Connect follower parent inverse
    mc.connectAttr(
        follower + '.pim', mm + '.i[{}]'.format(int(mo) + 1), f=1)

    dm = mc.createNode('decomposeMatrix', n='{}_dm'.format(basename, suffix))

    mc.connectAttr(mm + '.o', dm + '.imat', f=1)
    return [mm, dm]


def matrix_constraint(
        leader, followers, chn=(1, 1, 1, 1), mo=True, suffix='matrix'):
    rv = []
    for follower in as_list(followers):

        mm, dm = create_matrix_nodes(leader, follower, mo, suffix)
        mc.connectAttr(mm + '.o', dm + '.imat', f=1)
        if chn[0] == 1:
            mc.connectAttr(dm + '.ot', follower + '.t', f=1)
        if chn[1] == 1:
            mc.connectAttr(dm + '.or', follower + '.r', f=1)
        if chn[2] == 1:
            mc.connectAttr(dm + '.os', follower + '.s', f=1)
        if chn[3] == 1:
            mc.connectAttr(dm + '.osh', follower + '.sh', f=1)
        jo_attr = '{}.jo'.format(follower)
        if mc.objExists(jo_attr):
            mc.setAttr(jo_attr, 0, 0, 0)
        rv.append([mm, dm])

    return rv
