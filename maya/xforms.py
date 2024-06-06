import math
from functools import reduce
import operator

import maya.cmds as mc
import pymel.core as pm
import maya.api.OpenMaya as om
from maya.api._OpenMaya_py2 import MMatrix

from smks_core.logging import LOGGER, Indent
from smks_core.exceptions import ParallelError
from smks_core.maya.scene import load_plugin

from smks_core.python.lists import as_list, is_empty_list_of_lists
from smks_core.python.math_tools import (get_normalized_vector,
                                         similar_float_lists)
from smks_core.python.math_tools import get_difference_vector
from smks_core.python.math_tools import get_dot_product
from smks_core.python.math_tools import get_coordinates_average
from smks_core.python.math_tools import get_max_distance

from smks_core.maya.pymel.get import get_pm_types


class MayaXform:
    TRANSFORM = 'transform'
    JOINT = 'joint'


TRANSFORM_TYPES = (MayaXform.TRANSFORM, MayaXform.JOINT)

PM_TRANSFORM_TYPES = get_pm_types(TRANSFORM_TYPES)

# IDENTITY MATRIX
IDENTITY = [1.0, 0.0, 0.0, 0.0,
            0.0, 1.0, 0.0, 0.0,
            0.0, 0.0, 1.0, 0.0,
            0.0, 0.0, 0.0, 1.0]
DEFAULT_SCALE = (1,) * 3
ROTATE_ORDERS = ['xyz',
                 'yzx',
                 'zxy',
                 'xzy',
                 'yxz',
                 'zyx']


def get_distance_between_items(item_a, item_b):
    position_a = pm.xform(item_a, q=True, t=True, ws=True)
    position_b = pm.xform(item_b, q=True, t=True, ws=True)
    # return get_distance_between_positions(position_a, position_b)

    # Create two 3D coordinates (vertices)
    vector_a = pm.datatypes.Vector(*position_a)
    vector_b = pm.datatypes.Vector(*position_b)

    # Calculate the distance between the two vertices
    distance = vector_a.distanceTo(vector_b)

    # Print the result
    print("Distance:", distance)
    return distance


def get_item_position(item):
    if len(mc.ls(item, fl=True)) != 1:
        raise RuntimeError('Please provide only a single item')
    return mc.xform(item, q=True, ws=True, t=True)


def update_matrix_position(origin_matrix, new_position):
    assert len(new_position) == 3, f'Expected a 3 dimensional vector position,'\
                                   f' got: {new_position} of type: ' \
                                   f'{type(new_position)}.'
    length = len(origin_matrix)
    assert length == 16, f'Expected a 16 components matrix, got: {length}.'

    output_matrix = list(origin_matrix)
    output_matrix[12:15] = new_position

    length = len(output_matrix)
    assert length == 16, f'Invalid output_matrix size: {length}.'
    return output_matrix


# def get_end_position(start_position, direction_vector, length):
#     """
#     Return an end position base on given start_position, direction vector,
#     and length
#     :param start_position:
#     :type start_position:
#     :param direction_vector:
#     :type direction_vector:
#     :param length:
#     :type length:
#     :return:
#     :rtype:
#     """
#     return [
#         start + (direction * length)
#         for direction, start in zip(start_position, direction_vector)]


def get_end_position(start_position, direction_vector, length):
    """
    Calculate the end position of a 3D line segment given a start position,
    direction vector, and length value.
    """
    # Normalize direction vector
    magnitude = math.sqrt(
        direction_vector[0] ** 2 + direction_vector[1] ** 2 + direction_vector[
            2] ** 2)
    direction_vector = (
        direction_vector[0] / magnitude, direction_vector[1] / magnitude,
        direction_vector[2] / magnitude)

    # Calculate end position
    end_position = (start_position[0] + direction_vector[0] * length,
                    start_position[1] + direction_vector[1] * length,
                    start_position[2] + direction_vector[2] * length)

    return end_position

def get_projected_position(item_a, item_b, length_factor=1):

    start_position = pm.xform(item_a, q=True, ws=True, t=True)
    end_position = pm.xform(item_b, q=True, ws=True, t=True)
    direction_vector = [end - start for end, start in
                        zip(end_position, start_position)]
    length = get_distance_between_items(item_a, item_b)
    target_length = length + (length_factor * length)

    project_position = get_end_position(start_position, direction_vector,
                                        target_length)
    return project_position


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
        raise RuntimeError('Expected a list of items, got: {}'.format(items))

    flatten_items = pm.ls(items, flatten=True)
    positions = []
    for item in flatten_items:
        raw_positions = pm.xform(item, q=True, ws=True, t=True)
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
        for position in coordinates_3d:
            positions.append(position)

    average_position = get_coordinates_average(positions)
    if create_loc:
        locator = pm.spaceLocator(n='average_position_loc#')[0]
        pm.xform(locator, ws=True, t=average_position)
    return average_position


# def get_pivots_size(items):
#     """Return higher distance"""
#     higher_distance = 0.0
#     for item_a, item_b in zip(items, reversed(items)):
#         if item_a != item_b:
#             LOGGER.info(
#                 "{}- item_a: '{}', item_b: '{}'".format(SPACE, item_a, item_b))
#             distance = get_distance_between_items(item_a, item_b)
#             LOGGER.info('{}distance: {}'.format(SPACE * 2, distance))
#
#             if distance > higher_distance:
#                 higher_distance = distance
#
#     LOGGER.info('{}higher_distance: {}'.format(SPACE, higher_distance))
#     return higher_distance


def get_pivots_size(items):
    """
    Get the position of each given item in the items list, and passes it to
    get_max_distance function to return the maximum existing distance between
    any set of two points from the list.
    :param items: list of maya items
    :type items: list
    :return: maximum distance between any set of two items from the list
    :rtype: float
    """
    if not items:
        raise IndexError('Expected a non-empty list, got: {}'.format(items))
    if not isinstance(items, (list, tuple)):
        raise TypeError('Expected an items list, got {}'.format(type(items)))

    position_kwargs = {'q': True, 't': True, 'ws': True}
    point_coordinates = [pm.xform(item, **position_kwargs) for item in items]
    return get_max_distance(point_coordinates)


def get_chain_length(items):
    """
    return a float of the sum of the distances between each couple items on the
    given chain.
    """
    length = 0
    for i, item in enumerate(items):
        if i:
            segment_length = get_distance_between_items(
                items[i - 1], item)
            length += segment_length
    return length


def create_matrix_nodes(leader, follower, mo=True, suffix='mx_const'):
    """
    Set mo=True if you want to maintain offset default if True
    """
    load_plugin('matrixNodes')

    if type(leader) is not pm.nodetypes.Transform:
        leader = pm.PyNode(leader)
    if type(follower) is not pm.nodetypes.Transform:
        follower = pm.PyNode(follower)
    # master_wim = mc.getAttr(leader + '.wim')

    basename = '_'.join([_f for _f in [follower.name(), leader.name(),
                                       suffix] if _f])
    mm = pm.createNode('multMatrix', n=f'{basename}_mm')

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

    dm = pm.createNode(f'decomposeMatrix', n='{basename}_dm')

    # mc.connectAttr(mm + '.o', dm + '.imat', f=1)
    pm.connectAttr(mm.o, dm.imat, f=True)
    return [mm, dm]


def matrix_constraint(
        leader, followers, chn=(1, 1, 1, 1), mo=True, suffix='mx_const'):
    """
    Perform a MatrixConstraint applied by given leader, on each provided
    followers.
    """
    if type(leader) is not pm.nodetypes.Transform:
        leader = pm.PyNode(leader)

    rv = []
    for follower in as_list(followers):
        if type(follower) is not pm.nodetypes.Transform:
            follower = pm.PyNode(follower)

        mm, dm = create_matrix_nodes(leader, follower, mo, suffix)

        for i, _ in enumerate(['t', 'r', 's', 'sh']):
            if chn[i] == 1:
                pm.connectAttr(f'{dm}.o{_}', f'{follower}.{_}', f=1)

        if '.JointOrient' in follower.listAttr():
            follower.jo.set([0, 0, 0])
        rv.append([mm, dm])

    return rv


def check_item_matrix(item, ref_matrix):
    """
    Check that given item's world matrix is equal to ref_matrix.
    :param item: item to check
    :type item: pm.nt.Transform
    :param ref_matrix: tuple or list of 16 values
    :type ref_matrix: list, tuple
    :return: True if items' world matrix is equal to ref_matrix.
    :rtype: bool
    """
    item_matrix = pm.xform(item, q=True, ws=True, matrix=True)
    if not similar_float_lists(item_matrix, ref_matrix):
        raise ValueError(f'Expected matrix:\n{ref_matrix}\nfor new item {item}, got:\n'
                         f'{item_matrix}')
    return True


def get_mirror_position(item, parent, mirror_vector=(-1, 1, 1)):
    """
    Return a mirror position based on item's world position minus
    mirror_parent's world position, multiplied by mirror_direction
    :param item:
    :type item:
    :param parent:
    :type parent:
    :param mirror_vector: to be multiplied with x, y, z positions
    :type mirror_vector: tuple, list
    :return:
    :rtype:
    """
    return [iwp * mir - pwp for iwp, pwp, mir in zip(
            pm.xform(item, q=True, ws=True, t=True),
            pm.xform(parent, q=True, ws=True, t=True),
            mirror_vector)]


def get_world_matrix(transform):
    return pm.xform(transform, q=True, ws=True, matrix=True)


def set_world_matrix(transform, matrix):
    LOGGER.info(f'Setting {transform} matrix {matrix} ...')
    pm.xform(transform, ws=True, matrix=matrix)
    # pm.refresh()


def get_difference_vector_from_items(initial_item, terminal_item):
    """
    Return the displacement or change in position from initial_item to
    terminal_item.
    :param initial_item: item which position will be the origin of the
    calculated vector.
    :type initial_item: pm.nt.Transform, pm.nt.Joint
    :param terminal_item: item which position will be the end point of the
    calculated vector.
    :type terminal_item: pm.nt.Transform, pm.nt.Joint
    :return: difference_vector
    :rtype: (float, float, float)
    """
    ind = Indent(0)
    if any([not initial_item, not terminal_item]):
        raise ValueError(f'Expected both a source and a destination items, '
                         f'got: \'{initial_item}\', \'{terminal_item}\'.')
    kwargs = {'q': True, 'ws': True, 't': True}
    initial_point = pm.xform(initial_item, **kwargs)
    terminal_point = pm.xform(terminal_item, **kwargs)
    difference_vector = get_difference_vector(initial_point, terminal_point)
    return difference_vector


def get_local_normalized_vector(initial_item, terminal_item):
    """
    Get the difference or displacement vector from initial_item to
    terminal_item and return it normalized.
    :param initial_item: source item which position will be the vector's
    starting point.
    :type initial_item: pm.nt.Transform, pm.nt.Joint
    :param terminal_item: destination item which position will be the vector's
    end point.
    :type terminal_item: pm.nt.Transform, pm.nt.Joint
    :return: local 3d vector
    :rtype: tuple, list
    """
    if any([not initial_item, not terminal_item]):
        raise ValueError(f'Expected both a source and a destination items, '
                         f'got: \'{initial_item}\', \'{terminal_item}\'.')
    local_position = get_difference_vector_from_items(initial_item,
                                                      terminal_item)
    local_vector = get_normalized_vector(local_position)
    return local_vector


def get_dot_projection(origin_item, vector1_item, vector2_item):
    """
    Calculate the intersection of vector1 and vector2, originating from the
    same origin item.
    :param origin_item: origin point item.
    :type origin_item: pm.nt.Transform, pm.nt.Joint
    :param vector1_item: end point of the vector1.
    :type vector1_item: pm.nt.Transform, pm.nt.Joint
    :param vector2_item: end point of the vector 2.
    :type vector2_item: pm.nt.Transform, pm.nt.Joint
    :return: intersection point of vector1, projected perpendicularly onto
    vector2
    :rtype: (float, float, float)
    """
    kwargs = {'q': True, 'ws': True, 't': True}

    origin_vector = pm.xform(origin_item, **kwargs)
    vector1_item_world_pos = pm.xform(vector1_item, **kwargs)
    vector2_item_world_pos = pm.xform(vector2_item, **kwargs)
    vector1 = [a - b for a, b in zip(vector1_item_world_pos, origin_vector)]
    vector2 = [a - b for a, b in zip(vector2_item_world_pos, origin_vector)]
    normalized_vector1 = get_normalized_vector(vector1)
    dot_product = get_dot_product(normalized_vector1, vector2)
    intersection_point = [(v1 * dot_product) + origin for v1, origin
                          in zip(normalized_vector1, origin_vector)]
    return intersection_point


def get_lines_intersection_point(a1, a2, b1, b2):
    """
    Find the intersection point of 2 non-parallel lines.
    line_a is defined by points a1 and a2.
    line_b is defined by points b1 and b2.
    Note: the intersection point may be outside the range of the given segments.
    :param a1: first point coordinates of line a
    :type a1: tuple, list
    :param a2: second point coordinates of line a
    :type a2: tuple, list
    :param b1: first point coordinates of line b
    :type b1: tuple, list
    :param b2: second point coordinates of line b
    :type b2: tuple, list
    :return: intersection point coordinates
    :rtype: tuple, list
    """
    # Create Maya vectors for the lines
    vector_a_start = om.MVector(*a1)
    vector_a_end = om.MVector(*a2)

    vector_b_start = om.MVector(*b1)
    vector_b_end = om.MVector(*b2)

    # Calculate the direction vectors of the lines
    direction_a = vector_a_end - vector_a_start
    direction_b = vector_b_end - vector_b_start

    # Check if the lines are parallel
    cross_product = direction_a ^ direction_b
    if cross_product.length() < 1e-6:
        raise ParallelError('Lines are parallel, no intersection')

    # Calculate the parameter values for the intersection point
    t = (vector_b_start - vector_a_start) * (direction_b ^ cross_product) / \
        (cross_product * cross_product)
    u = (vector_b_start - vector_a_start) * (direction_a ^ cross_product) / \
        (cross_product * cross_product)

    # Calculate the intersection point
    intersection_point = vector_a_start + (t * direction_a)

    return [intersection_point.x, intersection_point.y, intersection_point.z]

def add_world_matrix_and_translation(item, item_to_move, axis,
                                     translation_value):
    matrix = pm.xform(item, q=True, ws=True, matrix=True)
    pm.xform(item_to_move, ws=True, matrix=matrix)
    translation = [a * translation_value for a in axis]
    pm.move(*translation, item_to_move, relative=True, objectSpace=True)


def set_limits(item, channel, settings):
    """
    Set transform limits
    Args:
        item: item to set the limits of.
        channel (str): t for translations, r for rotations, s for scales.
        settings: tuple or list of settings tuple

    Example:
        ((), (0, 0), (0, 0)) will limit both y and z axes but leave x unlimited
        ((None, 10), (), ()) will only set a maximum limit on x

    Raises:
        ValueError if none of the sub tuples or lists contain any value
    """
    assert type(settings) in (tuple, list)
    assert channel in 'trs'
    assert len(channel) == 1

    if is_empty_list_of_lists(settings):
        raise ValueError(f'Unable to define limit kwargs from empty settings '
                         f'such as: {settings}.')

    kwargs = {}
    axes = 'xyz'
    for i, axis_settings in enumerate(settings):
        axis = axes[i]
        if axis_settings:
            assert len(axis_settings) == 2

            enables = []
            limits = []
            for m, limit in enumerate(axis_settings):
                not_none = limit is not None
                enables.append(not_none)
                limits.append(limit if not_none else 0)
            kwargs[f'e{channel}{axis}'] = enables
            kwargs[f'{channel}{axis}'] = limits
    if not kwargs:
        raise ValueError(f'Unable to define limit kwargs from settings:'
                         f' {settings}')
    pm.transformLimits(item, **kwargs)


def get_oriented_pivot_from_loop() -> MMatrix:
    """
    Returns:


    Use:

    if __name__ == "__main__":
    pivot_matrix = get_pivot()

    loc = cmds.spaceLocator()[0]
    cmds.xform(loc, matrix=pivot_matrix)
    """
    sel = mc.ls(sl=True, flatten=True)
    vertices = mc.ls(mc.polyListComponentConversion(sel, toVertex=True),
                       flatten=True)

    if len(vertices) < 3:
        raise RuntimeError("At least 3 vertices should be selected.")

    # let's gather the position of each selected vertex as an MVector
    # to make the math easier down the line
    positions = []
    for vert in vertices:
        position = om.MVector(mc.xform(vert, query=True, worldSpace=True,
                                       translation=True))
        positions.append(position)

    # the center is the average of all the vertex positions
    center = reduce(operator.add, positions) / len(positions)

    # Now let's figure out the orientation

    # Since all our points are supposed to be on the same plane, let's compute
    # the orientation of the triangle represented by our first 3 points
    a, b, c, *_ = positions

    ab = b - a
    ac = c - a

    # The normal of our plane is the cross product of ac and ab
    normal = (ac ^ ab).normal()

    # the last vector needed to build our matrix is
    # the vector perpendicular to the other two vectors
    tertiary = (ab ^ normal).normal()

    return om.MMatrix([ab.x, ab.y, ab.z, 0,
                       normal.x, normal.y, normal.z, 0,
                       tertiary.x, tertiary.y, tertiary.z, 0,
                       center.x, center.y, center.z, 1])
