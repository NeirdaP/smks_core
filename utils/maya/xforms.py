import maya.cmds
import logging
from smks_core.utils.python import math_tools


SPACE = ' ' * 4


def get_distance_between_items(item_a, item_b):
    position_a = maya.cmds.xform(item_a, q=True, t=True, ws=True)
    position_b = maya.cmds.xform(item_b, q=True, t=True, ws=True)
    return math_tools.get_distance_between_positions(position_a, position_b)


def get_item_position(item):
    if len(maya.cmds.ls(item, fl=True)) != 1:
        raise RuntimeError('Pleave provide only a single item')
    return maya.cmds.xform(item, q=True, ws=True, t=True)


def get_pivots_center(items, create_loc=False):
    '''
    Returns given item pivots average position
    '''
    logger = logging.getLogger("smks_core.maya")

    if not items:
        message = 'Please provide items'
        logging.error(message)
        raise RuntimeError(message)

    logger.debug('items:')
    for item in items:
        logger.debug('{}- {}'.format(SPACE, item))

    flatten_items = maya.cmds.ls(items, flatten=True)
    positions = []
    logger.debug('flatten_items:')
    for item in flatten_items:
        logger.debug('{}- {}'.format(SPACE, item))
        raw_positions = maya.cmds.xform(item, q=True, ws=True, t=True)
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
        locator = maya.cmds.spaceLocator(n='average_position_loc#')[0]
        maya.cmds.xform(locator, ws=True, t=average_position)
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
        node = maya.cmds.createNode(
            'transform', name='_'.join(['lookat', name, 'tmp']))
        shape = maya.cmds.createNode(
            'locator',
            parent=node,
            name='_'.join(['lookat', name, 'tmp', 'Shape']))
        logger.debug('{}name: {}'.format(SPACE, name))
        logger.debug('{}position: {}'.format(SPACE, position))
        maya.cmds.xform(node, ws=True, t=position)
        nodes.append(node)
    center_object, aim_object, up_object = nodes

    maya.cmds.aimConstraint(
        aim_object,
        center_object,
        aimVector=aimVector,
        upVector=upVector,
        worldUpType='object',
        worldUpObject=up_object)
    matrix = maya.cmds.xform(center_object, q=True, ws=True, matrix=True)

    maya.cmds.delete(nodes)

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
