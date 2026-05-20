from __future__ import annotations

# ─────────────────────────────────────────────────────────────
# Pymel
from pymel import core as pm
from pymel.core.datatypes import Vector
from pymel.core.nodetypes import Transform



# ─────────────────────────────────────────────────────────────
# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.maths import (get_coordinates_average,
                                            get_max_distance,
                                            similar_float_lists, AXES, Vector3,
                                            DEFAULT_MIRROR_PLANE)
from smks_core.src.smks_utils.maths.vectors.utils import valid_axis

from smks_core.src.smks_utils.python import check_type, is_empty_list_of_lists

# ─────────────────────────────────────────────────────────────
# Maya
from smks_core.src.maya.core.maths_utils import (get_left_handed_matrix,
                                                 update_matrix_position,
                                                 get_matrix_from_position)
from smks_core.src.maya.core.nodes.dag.constants import MAYA_IDENTITY
from smks_core.src.maya.core.nodes.dag.transforms.utils import (
    get_world_position)
from smks_core.src.maya.core.enums import MirrorPlane
from smks_core.src.maya.core.nodes.transform_utils import get_world_matrix

# ─────────────────────────────────────────────────────────────
# Core - Pymel
from smks_core.src.pymel.core.maths_utils import get_end_position
from smks_core.src.pymel.core.nodes.dag.xforms import PM_TRANSFORM_TYPES

MAYA_IDENTITY = tuple(MAYA_IDENTITY)

def get_create_at_center_matrices(selected_items):
    matrix = get_matrix_from_position(get_pivots_center(selected_items))
    return [matrix, ]


def get_pivots_center(items, create_loc=False):
    """Returns given item pivots average position."""
    if not items:
        raise ValueError(f'Expected a list of items, got: {items}')

    flatten_items = pm.ls(items, flatten=True)
    positions = []
    for item in flatten_items:
        raw_positions = pm.xform(item, q=True, ws=True, t=True)
        values_amount = len(raw_positions)
        if values_amount % 3:
            raise RuntimeError(
                f'Position should be a 3 float list. Found a {values_amount} '
                f'{type(raw_positions[0])} {type(raw_positions)}')
        coordinates_3d = [
            raw_positions[i:i + 3] for i in range(0, len(raw_positions), 3)]
        for position in coordinates_3d:
            positions.append(position)

    average_position = get_coordinates_average(positions)
    if create_loc:
        locator = pm.spaceLocator(n='average_position_loc#')[0]
        pm.xform(locator, ws=True, t=average_position)
    return average_position


def get_distance_between_items(item_a: str | Transform,
                               item_b: str | Transform) -> float:
    position_a = pm.xform(item_a, q=True, t=True, ws=True)
    position_b = pm.xform(item_b, q=True, t=True, ws=True)
    # return get_distance_between_positions(position_a, position_b)

    # Create two 3D coordinates (vertices)
    vector_a = pm.datatypes.Vector(*position_a)
    vector_b = pm.datatypes.Vector(*position_b)

    # Calculate the distance between the two vertices
    distance = vector_a.distanceTo(vector_b)

    # Print the result
    return distance


def get_projected_position(item_a, item_b, length_factor=1):

    start_position = get_world_position(f'{item_a}')
    end_position = pm.xform(item_b, q=True, ws=True, t=True)
    direction_vector = [end - start for end, start in
                        zip(end_position, start_position)]
    length = get_distance_between_items(item_a, item_b)
    target_length = length + (length_factor * length)

    # project_position = get_end_position(start_position, direction_vector,
    #                                     target_length)
    project_position = get_end_position(start_position, direction_vector,
                                        length)
    return project_position


def get_pivots_size(items: list):
    """
    Get the position of each given item in the items list, and passes it to
    get_max_distance function to return the maximum existing distance between
    any set of two points from the list.
    Args:
        items: list of maya items

    Returns:
        Maximum distance between any set of two items from the list
    """
    if not items:
        raise IndexError(f'Expected a non-empty list, got: {items}')
    if not isinstance(items, (list, tuple)):
        raise TypeError(f'Expected an items list, got {type(items)}')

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
        raise ValueError(f'Expected matrix:\n{ref_matrix}\nfor new item '
                         f'{item}, got:\n{item_matrix}')
    return True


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
    if any([not initial_item, not terminal_item]):
        raise ValueError(f'Expected both a source and a destination items, '
                         f'got: \'{initial_item}\', \'{terminal_item}\'.')
    kwargs = {'q': True, 'ws': True, 't': True}
    initial_point = pm.xform(initial_item, **kwargs)
    terminal_point = pm.xform(terminal_item, **kwargs)
    # difference_vector = get_difference_vector(initial_point, terminal_point)
    initial_vector = Vector(initial_point)
    terminal_vector = Vector(terminal_point)
    difference_vector = terminal_vector - initial_vector
    return difference_vector


def get_local_normalized_vector(initial_item, terminal_item) -> tuple:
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
    if not all([initial_item, terminal_item]):
        raise ValueError(f'Expected both a source and a destination items, '
                         f'got: \'{initial_item}\', \'{terminal_item}\'.')
    local_position = get_difference_vector_from_items(initial_item,
                                                      terminal_item)
    # local_vector = get_normalized_vector(local_position)
    local_vector = Vector(local_position)
    normalized_vector = local_vector.normal()
    return normalized_vector.x, normalized_vector.y, normalized_vector.z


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
    vector1 = Vector(vector1)
    # normalized_vector1 = get_normalized_vector(vector1)
    normalized_vector1 = vector1.normal()
    # dot_product = get_dot_product(normalized_vector1, vector2)
    dot_product = normalized_vector1.dot(vector2)
    intersection_point = [(v1 * dot_product) + origin for v1, origin
                          in zip(normalized_vector1, origin_vector)]
    return intersection_point


def add_world_matrix_and_translation(item, item_to_move, axis,
                                     translation_value):
    matrix = pm.xform(item, q=True, ws=True, matrix=True)
    pm.xform(item_to_move, ws=True, matrix=matrix)
    translation = [a * translation_value for a in axis]
    pm.move(*translation, item_to_move, relative=True, objectSpace=True)


def set_limits(item: str | Transform,
               channel: str,
               settings: tuple | list):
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
    check_type(settings, (tuple, list))
    if not channel in 'trs' or not len(channel) == 1:
        raise ValueError(f'Expected a either \'t\', \'r\' or \'s\', got: '
                         f'{channel}.')

    if is_empty_list_of_lists(settings):
        raise ValueError(f'Unable to define limit kwargs from empty settings '
                         f'such as: {settings}.')

    kwargs = {}
    for i, axis_settings in enumerate(settings):
        axis = AXES[i]
        if axis_settings:
            amount = len(axis_settings)
            if not amount == 2:
                raise ValueError(f'Expected 2 axis settings, got: {amount}')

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


def get_evenly_spaced_matrices_along_curve(
        amount: int, curve: Transform,
        ref_orient_matrix=MAYA_IDENTITY) -> list:
    """
    Create the queried amount of joints, evenly spaced along the given
    curve.
    Args:
        amount: amount of joint
        curve: reference curve
        ref_orient_matrix: matrix to use as an orientation reference.
        (its position coordinate components will be ignored).

    Returns:
        List of matrices
    """
    curve_length = pm.arclen(curve)
    LOGGER.info(f'curve_length: {curve_length}')
    if curve_length == 0:
        raise ValueError(f'Expected a curve length, got: {curve_length}')

    if amount is None or amount < 2:
        raise ValueError(f"Expected minimum amount of 2, got: {amount}.")

    # Calculate the parameter interval between the points
    param_interval = curve_length / (amount - 1)

    # Iterate through the points and get their coordinates
    matrices = []
    for i in range(amount):
        # Calculate the parameter value for the current point
        parameter = i * param_interval / curve_length

        # Get the position of the point on the curve at the given parameter
        point = pm.pointOnCurve(curve, parameter=parameter, position=True)
        matrix = update_matrix_position(ref_orient_matrix, point)
        matrices.append(matrix)
    return matrices


def mirror_transform(transforms=None, across=MirrorPlane.X, behaviour=True):
    """
    Mirrors transform across hyperplane. TODO - DOES NOT WORK

    transforms -- list of Transform or string.
    across -- plane which to mirror across.
    behaviour -- bool

    """

    # No specified transforms, so will get selection
    if transforms is None:
        transforms = pm.selected(type='transform')
    # Check to see all provided objects is an instance of pymel transform node,
    elif not all(map(lambda x: isinstance(x, pm.nt.Transform), transforms)):
        raise ValueError("Passed node which wasn't of type: Transform")

    LOGGER.info(f'Mirroring {transforms} across: {across}...')

    # Validate plane which to mirror across,
    if across not in MirrorPlane:
        raise ValueError(f"Expected {MirrorPlane}, got: {across}.")

    for transform in transforms:

        # Get the world-space matrix, as a list of 16 float values
        mtx = pm.xform(transform, q=True, ws=True, m=True)

        # Invert rotation columns,
        rx = [n * -1 for n in mtx[0:9:4]]
        ry = [n * -1 for n in mtx[1:10:4]]
        rz = [n * -1 for n in mtx[2:11:4]]

        # Invert translation row,
        t = [n * -1 for n in mtx[12:15]]

        # Set matrix based on given plane, and whether to include behaviour or
        # not.
        if across is MirrorPlane.Z:
            mtx[14] = t[2]  # set inverse of the Z translation

            # Set inverse of all rotation columns but for the one we've set
            # translate to.
            if behaviour:
                mtx[0:9:4] = rx
                mtx[1:10:4] = ry

        elif across is MirrorPlane.X:
            mtx[12] = t[0]  # set inverse of the X translation

            if behaviour:
                mtx[1:10:4] = ry
                mtx[2:11:4] = rz
        else:
            mtx[13] = t[1]  # set inverse of the Y translation

            if behaviour:
                mtx[0:9:4] = rx
                mtx[2:11:4] = rz

        # Finally set matrix for transform,
        pm.xform(transform, ws=True, m=mtx)


def get_left_handed_matrix_from_transform(transform: Transform):
    matrix = get_world_matrix(f'{transform}')
    return get_left_handed_matrix(matrix)


def get_main_axis(item, child):
    """Get Main Axis."""
    relatives = pm.listRelatives(child, parent=True, fullPath=True)
    child_parent = None
    if relatives:
        child_parent = relatives[0]

    listed_homonyms = pm.ls(item, long=True)

    chain_main_axis = [0, 0, 0]
    if listed_homonyms:
        if len(listed_homonyms) > 1:
            raise RuntimeError(f"More than one item is named like child: "
                               f"'{child}'.")
        else:
            item = listed_homonyms[0]

    if child_parent != item:
        raise RuntimeError(f"child_item '{child}' is not an actual child of "
                           f"item '{item}'.")
        # raise RuntimeError(message)

    # translates = pm.getAttr('.'.join((str(child), 't')))[0]
    translates = child.translate.get()
    abs_translates = [abs(t) for t in translates]
    max_value = max(abs_translates)
    for i, abs_translate in enumerate(abs_translates):
        if abs_translate == max_value:
            if not abs_translate:
                raise RuntimeError(f'Max translate for item {item} is: '
                                   f'{abs_translate}')
            chain_main_axis[i] = translates[i] / abs_translate
    return tuple(chain_main_axis)


def get_smart_main_axis(main_item, ref_item):
    """Get Smart Main Axis."""
    main_axis = get_main_axis(main_item, ref_item)
    valid_main_axis = valid_axis(main_axis)
    if not valid_main_axis:
        main_duplicate = pm.duplicate(main_item, po=True)[0]
        ref_duplicate = pm.duplicate(ref_item, po=True)[0]
        pm.parent(ref_duplicate, main_duplicate)
        main_axis = get_main_axis(main_duplicate, ref_duplicate)
        valid_main_axis = valid_axis(main_axis)
        pm.delete(main_duplicate, ref_duplicate)
    if valid_main_axis:
        return main_axis
    else:
        msg = f"Unable to get any valid main axis from ref_item '{ref_item}'."
        LOGGER.error(msg)
        raise RuntimeError(msg)


def mirror_joint(joint, mirror_plane: Vector3=DEFAULT_MIRROR_PLANE):
    """Mirror given joints and rename them appropriately."""
    joints_to_mirror = [joint]
    relatives = pm.listRelatives(joint, ad=True)
    joints_to_mirror.extend(list(reversed(relatives)))

    mirrored_joints = pm.mirrorJoint(joint,
                                     mirrorYZ=mirror_plane.x,
                                     mirrorXZ=mirror_plane.y,
                                     mirrorXY=mirror_plane.z,
                                     mirrorBehavior=True)

    joints_to_mirror_length = len(joints_to_mirror)
    mirrored_joints_length = len(mirrored_joints)
    if joints_to_mirror_length != mirrored_joints_length:
        raise IndexError(f'joints_to_mirror ({joints_to_mirror_length}) and '
                         f'mirrored joints ({mirrored_joints_length}) have '
                         f'different lengths.')

    # Rename mirrored_joints
    renamed_mirrored_joints = []
    replace_table = {'l': 'r', 'r': 'l'}
    for j, joint_name in enumerate(mirrored_joints):
        name_parts = str(joint_name).split('_')
        for i, name_part in enumerate(name_parts):
            if name_part in replace_table:
                name_parts[i] = replace_table.get(name_part)

        joint_name_last_character = name_part[-1][-1]
        joints_to_mirror_last_character = str(joints_to_mirror[j])[-1]
        if joint_name_last_character.isdigit():
            if not joints_to_mirror_last_character.isdigit():
                name_parts[i] = name_parts[i][:-1]
            else:
                if joint_name_last_character != \
                        joints_to_mirror_last_character:
                    name_parts[i] = name_parts[i][:-1]

        new_name = '_'.join(name_parts)

        # Insert a 'mirrored' name part
        if new_name != joint_name and pm.objExists(new_name):
            name_parts.insert(-1, 'mirrored')
            new_name = '_'.join(name_parts)

        renamed_joint = pm.rename(joint_name, new_name)
        renamed_mirrored_joints.append(renamed_joint)

    return renamed_mirrored_joints


def get_xform_incoming_connection_nodes(transform):
    check_type(transform, PM_TRANSFORM_TYPES, "transform")
    input_connections = set()
    for attr in 'trs':
        full_attr = f'{transform}.{attr}'
        connections = pm.listConnections(full_attr)
        for connection in connections:
            input_connections.add(connection)
        for axis in AXES:
            connections = pm.listConnections(f'{full_attr}{axis}')
        for connection in connections:
            input_connections.add(connection)

    return input_connections
