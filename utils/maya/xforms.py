from smks_core.logging import LOGGER, SPACE
import maya.cmds as mc
import pymel.core as pm
import maya.api.OpenMaya as om
from smks_core.utils.python import math_tools, list_tools
from . import scene
from smks_core.rigging import DEFAULT_AIM_AXIS
from smks_core.rigging import DEFAULT_UP_AXIS


def get_distance_between_items(item_a, item_b):
    position_a = pm.xform(item_a, q=True, t=True, ws=True)
    position_b = pm.xform(item_b, q=True, t=True, ws=True)
    return math_tools.get_distance_between_positions(position_a, position_b)


def get_item_position(item):
    if len(mc.ls(item, fl=True)) != 1:
        raise RuntimeError('Pleave provide only a single item')
    return mc.xform(item, q=True, ws=True, t=True)


def get_facing_ratios(item, world_axis):
    world_mat = pm.xform(item, q=True, m=True, ws=True)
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
    if not items:
        LOGGER.info('items: {}'.format(items))
        raise RuntimeError('Please provide items')

    LOGGER.debug('items:')
    for item in items:
        LOGGER.debug('{}- {}'.format(SPACE, item))

    flatten_items = pm.ls(items, flatten=True)
    positions = []
    LOGGER.debug('flatten_items:')
    for item in flatten_items:
        LOGGER.debug('{}- {}'.format(SPACE, item))
        raw_positions = pm.xform(item, q=True, ws=True, t=True)
        LOGGER.debug('{}raw_positions: {}'.format(SPACE * 2, raw_positions))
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
        LOGGER.debug('{}coordinates_3d:'.format(SPACE * 3))
        for position in coordinates_3d:
            LOGGER.debug('{}position: {}'.format(SPACE * 4, position))
            positions.append(position)
    LOGGER.debug('positions:')
    for position in position:
        LOGGER.debug('{}- {}'.format(SPACE, position))

    average_position = math_tools.get_coordinates_average(positions)
    LOGGER.debug('average_position: {}'.format(average_position))
    if create_loc:
        locator = pm.spaceLocator(n='average_position_loc#')[0]
        pm.xform(locator, ws=True, t=average_position)
    return average_position


def get_pivots_size(items):
    """Return higher distance"""
    higher_distance = 0.0
    for item_a, item_b in zip(items, reversed(items)):
        if item_a != item_b:
            LOGGER.debug(
                "{}- item_a: '{}', item_b: '{}'".format(SPACE, item_a, item_b))
            distance = get_distance_between_items(item_a, item_b)
            LOGGER.debug('{}distance: {}'.format(SPACE * 2, distance))

            if distance > higher_distance:
                higher_distance = distance

    LOGGER.debug('{}higher_distance: {}'.format(SPACE, higher_distance))
    return higher_distance


def get_lookat_matrix(
        center,
        aim_target_position,
        up_target_position,
        aim_axis=DEFAULT_AIM_AXIS,
        up_axis=DEFAULT_UP_AXIS):
    """
    Return a matrix from given center with a look at orientation
    :param center:
    :type center:
    :param aim_target_position: aim targets's world position
    :type aim_target_position: tuple, list
    :param up_target_position: up target's world position
    :type up_target_position: tuple, list
    :param aim_axis: default_aim_axis
    :type aim_axis: tuple
    :param up_axis: default_up_axis
    :type up_axis: tuple
    :return:
    :rtype:
    """
    LOGGER.info('center: {}'.format(center))
    LOGGER.info('aim_target_position: {}'.format(aim_target_position))
    LOGGER.info('up_target_position: {}'.format(up_target_position))
    # matrix = list(lib.IDENTITY)
    nodes = []
    if not aim_target_position:
        aim_target_position = [c + aim_axis[i] for i, c in enumerate(center)]
    LOGGER.info('aim_target_position: {}'.format(aim_target_position))

    if not up_target_position:
        up_target_position = [c + up_axis[i] for i, c in enumerate(center)]
    LOGGER.info('up_target_position: {}'.format(up_target_position))

    settings = (
        ('center', center),
        ('aim', aim_target_position),
        ('up', up_target_position),
    )
    for name, position in settings:
        node = mc.createNode(
            'transform', name='_'.join(['lookat', name, 'tmp']))
        shape = mc.createNode(
            'locator', parent=node,
            name='_'.join(['lookat', name, 'tmp', 'Shape']))
        LOGGER.info('{}name: {}'.format(SPACE, name))
        LOGGER.info('{}position: {}'.format(SPACE, position))
        mc.xform(node, ws=True, t=position)
        nodes.append(node)
    center_object, aim_object, up_object = nodes

    mc.aimConstraint(
        aim_object,
        center_object,
        aimVector=aim_axis,
        upVector=up_axis,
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
            LOGGER.info(
                'getting length between {} and {}'.format(items[i - 1], item))
            segment_length = get_distance_between_items(
                items[i - 1], item)
            LOGGER.info(
                '{}segment_length: {}'.format(SPACE, segment_length))
            length += segment_length
    return length


def create_matrix_nodes(leader, follower, mo=True, suffix='mx_const'):
    """
    Set mo=True if you want to maintain offset default if True
    """
    scene.load_plugin('matrixNodes')

    if type(leader) is not pm.nodetypes.Transform:
        leader = pm.PyNode(leader)
    if type(follower) is not pm.nodetypes.Transform:
        follower = pm.PyNode(follower)
    # master_wim = mc.getAttr(leader + '.wim')

    basename = '_'.join(filter(None, [follower.name(), leader.name(), suffix]))
    mm = pm.createNode('multMatrix', n='{}_mm'.format(basename))

    if mo:
        # follower_m = mc.getAttr(follower + '.wm')
        # rp = list(mc.getAttr(follower + '.rp')[0])
        # rpt = list(mc.getAttr(follower + '.rpt')[0])
        rp = list(follower.rp.get())
        rpt = list(follower.rpt.get())
        rp_ofs = [-p - t for p, t in zip(rp, rpt)]

        rp_mat = [1.0, 0.0, 0.0, 0.0,
                  0.0, 1.0, 0.0, 0.0,
                  0.0, 0.0, 1.0, 0.0] + rp + [1.0]
        rp_imat = [1.0, 0.0, 0.0, 0.0,
                   0.0, 1.0, 0.0, 0.0,
                   0.0, 0.0, 1.0, 0.0] + rp_ofs + [1.0]

        mat = list(
            om.MMatrix(rp_mat) * om.MMatrix(follower.wm.get()) * om.MMatrix(
                leader.wim.get()))

        # Apply compound offset
        mm.i[0].set(mat)

        # Remove pivot offsets
        mm.i[3].set(rp_imat)

    # Connect leader world
    pm.connectAttr(leader.wm, mm.i[int(mo)], f=True)

    # Connect follower parent inverse
    pm.connectAttr(follower.pim, mm.i[int(mo) + 1], f=True)

    dm = pm.createNode('decomposeMatrix', n='{}_dm'.format(basename))

    # mc.connectAttr(mm + '.o', dm + '.imat', f=1)
    pm.connectAttr(mm.o, dm.imat, f=True)
    return [mm, dm]


def matrix_constraint(
        leader, followers, chn=(1, 1, 1, 1), mo=True, suffix='mx_const'):
    """
    Perfrom a MatrixConstraint applyied by given leader, on each provided
    folowers.
    """
    if type(leader) is not pm.nodetypes.Transform:
        leader = pm.PyNode(leader)

    rv = []
    for follower in list_tools.as_list(followers):
        if type(follower) is not pm.nodetypes.Transform:
            follower = pm.PyNode(follower)

        mm, dm = create_matrix_nodes(leader, follower, mo, suffix)

        for i, _ in enumerate(['t', 'r', 's', 'sh']):
            if chn[i] == 1:
                pm.connectAttr(
                    '{}.o{}'.format(dm, _), '{}.{}'.format(follower, _), f=1)
                # pm.connectAttr('{}.o{}'.format(dm.o, _))

        if '.JointOrient' in follower.listAttr():
            follower.jo.set([0, 0, 0])
        rv.append([mm, dm])

    return rv
