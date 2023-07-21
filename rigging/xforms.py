from smks_core.logging import LOGGER, SPACE, Indent
import pprint
import pymel.core as pm
import maya.cmds as mc
import maya.api.OpenMaya as om
from smks_core.utils.maya import xforms
from smks_core.utils.maya import shapes
from smks_core.utils.maya import decorators
from smks_core.utils.maya import TRANSFORM_TYPES
from ..utils.maya.attributes import XFORM_ATTRIBUTES
from . import DEFAULT_AIM_AXIS
from . import DEFAULT_UP_AXIS


@decorators.undoable
def snap_items(items_to_snap=[], target_items=[], indent=0):
    """snap given items"""
    ind = Indent(indent)

    if not target_items or not items_to_snap:
        LOGGER.error('Check inputs')
        return False

    LOGGER.debug('items_to_snap:')
    for item in items_to_snap:
        LOGGER.debug('{}- {}'.format(ind.nt(1), item))

    LOGGER.debug('target_items:')
    for item in target_items:
        LOGGER.debug('{}- {}'.format(ind.nt(1), item))

    # Get target settings
    settings = {'ws': True}
    targets = []
    transform_item_types = list(TRANSFORM_TYPES)
    transform_item_types.append('locator')
    object_type = pm.objectType(target_items[0])
    if len(target_items) == 1 and object_type in transform_item_types:
        settings['matrix'] = pm.xform(
            target_items, q=True, ws=True, matrix=True)
        targets = list(target_items)
    else:
        atomic_components = shapes.get_atomic_components(target_items)
        LOGGER.info('{}atomic_components ({}):'.format(
            ind.nt(1), len(atomic_components)))
        for component in atomic_components:
            LOGGER.debug('{}- {}'.format(ind.nt(1), component))

        settings['translation'] = xforms.get_pivots_center(
            atomic_components)
        targets = list(atomic_components)

    LOGGER.debug('settings:')
    pprint.pprint(settings)

    LOGGER.debug('targets:')
    for target in targets:
        LOGGER.debug('{}- {}'.format(ind.nt(1), target))

    # Snap items
    for item in items_to_snap:
        LOGGER.debug(
            '{}Snapping item {} at the center of {} targets...'.format(
                ind.nt(1), item, len(targets)))
        pm.xform(item, **settings)


def get_name_without_suffix(name, suffix):
    index = name.find(suffix)
    LOGGER.debug('index: {}'.format(index))
    if index > -1:
        LOGGER.debug(name[:index])
        return name[:index]
    else:
        LOGGER.warning(
            "Unable to find suffix '{}' in string '{}'".format(suffix, name))
        return name


def constraint_snap(item_to_snap, target_item, delete_const=True):
    p_const = pm.parentConstraint(target_item, item_to_snap)
    if delete_const:
        pm.delete(p_const)


def get_matching_target_item(item, target_suffix='_new_loc'):
    LOGGER.debug('{}Looking for a target_item...'.format(SPACE * 2))
    target_item = item + target_suffix
    LOGGER.debug('{}target_item: {}'.format(SPACE * 3, target_item))
    return target_item


def get_matching_item_to_snap(item, target_suffix='_new_loc'):
    LOGGER.debug(
        '{}Looking for an item_to_snap...'.format(SPACE * 2))
    item_to_snap = get_name_without_suffix(item, target_suffix)
    return item_to_snap


@decorators.undoable
def snap_by_name_pattern(
        target_suffix='_new_loc',
        selected_targets=True,
        constraint=False,
        force_unlock=False,
        delete_const=True,
        indent=0):

    ind = Indent(indent)

    selected_items = pm.ls(sl=True)
    LOGGER.debug('{} selected_items...'.format(len(selected_items)))

    snapped_couples = []
    attrs_to_relock = []
    for item in selected_items:
        LOGGER.debug('{}- {}'.format(ind.nt(1), item))
        if selected_targets:
            target_item = str(item)
            item_to_snap = get_matching_item_to_snap(
                target_item, target_suffix=target_suffix)
        else:
            item_to_snap = str(item)
            target_item = get_matching_target_item(
                item_to_snap, target_suffix=target_suffix)
        LOGGER.debug('{}item_to_snap: {}'.format(SPACE * 2, item_to_snap))
        LOGGER.debug('{}target_item: {}'.format(SPACE * 2, target_item))

        if not pm.objExists(item_to_snap):
            LOGGER.warning("item_to_snap '{}'' does not exist.")
        if not pm.objExists(target_item):
            LOGGER.warning("target_item '{}'' does not exist.")

        locked = False
        for attr in XFORM_ATTRIBUTES:
            attribute = '.'.join([item_to_snap, attr])
            if pm.getAttr(attribute, lock=True):
                LOGGER.debug('attribute {} is locked'.format(attribute))
                if not force_unlock:
                    locked = True
                else:
                    pm.setAttr(attribute, lock=False)
                    attrs_to_relock.append(attribute)

        if locked:
            LOGGER.warning(
                'Item {} has locked xform attributes and will be skipped. '
                'Use flag force_unlock if you want to snap locked items.')
            continue
        else:
            if constraint:
                constraint_snap(
                    item_to_snap, target_item, delete_const=delete_const)
            else:
                snap_items(
                    items_to_snap=[item_to_snap],
                    target_items=[target_item])
            snapped_couples.append([item_to_snap, target_item])

    for item_to_snap, target_item in snapped_couples:
        m1 = pm.xform(item_to_snap, q=True, ws=True, matrix=True)
        m2 = pm.xform(target_item, q=True, ws=True, matrix=True)
        LOGGER.debug('')
        LOGGER.debug('-' * 80)
        LOGGER.debug('item_to_snap: {}'.format(m1))
        LOGGER.debug('target_item : {}'.format(m2))
        LOGGER.debug('-' * 80)
        for i, (a, b) in enumerate(zip(m1, m2)):
            tolerance = 0.0001
            if not -tolerance < a - b < tolerance:
                LOGGER.debug(
                    'Snap failed on couple: {1}.{0} - {2}.{0}'.format(
                        i, item_to_snap, target_item))

    for attr in attrs_to_relock:
        pm.setAttr(attr, lock=True)
    LOGGER.debug('Snap done.')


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
    LOGGER.debug('center: {}'.format(center))
    LOGGER.debug('aim_target_position: {}'.format(aim_target_position))
    LOGGER.debug('up_target_position: {}'.format(up_target_position))
    # matrix = list(IDENTITY)
    nodes = []
    if not aim_target_position:
        aim_target_position = [c + aim_axis[i] for i, c in enumerate(center)]
    LOGGER.debug('aim_target_position: {}'.format(aim_target_position))

    if not up_target_position:
        up_target_position = [c + up_axis[i] for i, c in enumerate(center)]
    LOGGER.debug('up_target_position: {}'.format(up_target_position))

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
        LOGGER.debug('{}name: {}'.format(SPACE, name))
        LOGGER.debug('{}position: {}'.format(SPACE, position))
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


def aim_up_to_matrix(aim_vector, up_vector):
    aim = om.MVector(aim_vector[0], aim_vector[1], aim_vector[2]).normal()
    up = om.MVector(up_vector[0], up_vector[1], up_vector[2]).normal()

    # Calculer les axes X, Y et Z de la matrice de transformation
    x_axis = aim
    z_axis = (up ^ x_axis).normal()
    y_axis = (z_axis ^ x_axis).normal()

    # Créer une matrice de transformation à partir des axes X, Y et Z
    matrix = om.MMatrix([[x_axis.x, x_axis.y, x_axis.z, 0],
                         [y_axis.x, y_axis.y, y_axis.z, 0],
                         [z_axis.x, z_axis.y, z_axis.z, 0],
                         [0,        0,        0,        1]])
    return matrix


def position_to_matrix(position_vector):
    """
    Return an identity matrix (for orientation) with given position
    :param position_vector: 3D vector position (float, float, float)
    :type position_vector: tuple, list
    :return: identity matrix (for orientation) with given vector position
    :rtype: MMatrix
    """
    pos = om.MVector(*position_vector)
    matrix = [1, 0, 0, 0,
              0, 1, 0, 0,
              0, 0, 1, 0,
              pos.x, pos.y, pos.z, 1]
    return matrix
