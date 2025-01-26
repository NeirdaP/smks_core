from enum import Enum
from typing import List, Tuple

from maya.api import OpenMaya as om

from pymel import core as pm
from pymel.core.datatypes import Vector
from pymel.core.nodetypes import Transform, Joint

from smks_core.logging import LOGGER
from smks_core.maya.enums import MayaSide
from smks_core.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.maya.naming_conventions.naming_convention import (
    NamingConvention)
from smks_core.maya.nodes.create.dag import dag_node
from smks_core.maya.nodes.shapes.enums import MayaShape
from smks_core.maya.nodes.xforms.cmds import update_matrix_position
from smks_core.maya.nodes.xforms.constants import MAYA_IDENTITY

from smks_core.maya.maths.pymel import get_end_position
from smks_core.maya.rigging.constants import DEFAULT_SCALE
from smks_core.maya.rigging.create.config import DefaultNames
from smks_core.maya.nodes.create.elements import RigElement
from smks_core.maya.rigging.joints import set_joint_side

from smks_core.python.lists import is_empty_list_of_lists
from smks_core.python.math_tools import (get_coordinates_average,
                                         get_max_distance, similar_float_lists)
from smks_core.python.object_types import check_type


def get_distance_between_items(item_a, item_b) -> float:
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

    start_position = pm.xform(item_a, q=True, ws=True, t=True)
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


def get_mirror_position(
        item, parent,
        mirror_vector: Tuple[int, int, int]=(-1, 1, 1)) -> List[float]:
    """
    Return a mirror position based on item's world position minus
    mirror_parent's world position, multiplied by mirror_direction
    Args:
        item:
        parent:
        mirror_vector: to be multiplied with x, y, z positions.

    Returns:
    """
    return [iwp * mir - pwp for iwp, pwp, mir in zip(
            pm.xform(item, q=True, ws=True, t=True),
            pm.xform(parent, q=True, ws=True, t=True),
            mirror_vector)]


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


def create_transform(core_name=DefaultNames.TRANSFORM, matrix=None,
                     naming_convention=DEFAULT_NAMING_CONVENTION, parent=None,
                     side=None, scale=None):
    """
    Return a new joint item with a suffix _skin
    """
    rig_el = RigElement.TRANSFORM
    name = naming_convention.get_name(core_name, rig_el, side=side)
    return dag_node(name=name, matrix=matrix, parent=parent, scale=scale,
                    transform_type=RigElement.transform_type(rig_el))


def create_group(core_name=DefaultNames.GROUP, matrix=MAYA_IDENTITY,
                 naming_convention=DEFAULT_NAMING_CONVENTION, extra_part='',
                 parent=None, side=None, scale=DEFAULT_SCALE):
    """
    Return a new joint item with a suffix _skin
    """
    _rig_element = RigElement.GROUP
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=_rig_element, side=side,
                                      extra_part=extra_part)
    transform_type = RigElement.transform_type(_rig_element)
    return dag_node(name=name, matrix=matrix, parent=parent, scale=scale,
                    transform_type=transform_type)


def create_joint(core_name: str=DefaultNames.JOINT,
                 matrix: List[float]=None,
                 naming_convention: NamingConvention=None,
                 rig_element: RigElement=None,
                 parent: Transform=None,
                 shape_type: MayaShape=None,
                 side=None,
                 radius: float=None, extra_part: str=None, scale=None,
                 shape_direction=None,
                 shape_preset=None):
    """

    Args:
        core_name:
        matrix:
        naming_convention:
        rig_element:
        parent:
        shape_type:
        side:
        radius:
        extra_part:
        scale:
        shape_direction:
        shape_preset:

    Returns:
        Newly created joint

    Raises:
        ValueError: If newly created joint's rotation is not 0, 0, 0.
    """
    """
    Return a new joint item with a suffix _skin
    """
    if rig_element is None:
        rig_element = RigElement.JOINT

    if radius is None:
        radius = 1.0

    if extra_part is None:
        extra_part = ''

    if naming_convention is None:
        naming_convention = DEFAULT_NAMING_CONVENTION

    if side is None:
        side = MayaSide.CENTER

    check_type(side, str)

    name = naming_convention.get_name(core_name=core_name,
                                      item_type=rig_element,
                                      extra_part=extra_part, side=side)
    new_joint = dag_node(name=name, parent=parent, shape_type=shape_type,
                         matrix=matrix, scale=scale,
                         shape_direction=shape_direction,
                         shape_preset=shape_preset,
                         transform_type=RigElement.transform_type(rig_element))
    pm.makeIdentity(new_joint, t=False, r=True, s=False, apply=True)
    value = new_joint.r.get()

    expected = (0, ) *3
    if not tuple(value) == expected:
        raise ValueError(f'Expected {new_joint}.r of: {expected}, got: '
                         f'{value}.')

    new_joint.radius.set(radius)
    set_joint_side(new_joint, side)
    return new_joint


def create_skin_joint(core_name: str=DefaultNames.JOINT,
                    matrix: List[float]=None,
                    naming_convention: NamingConvention=None,
                    parent: Transform=None,
                    shape_type: MayaShape=None,
                    side=None,
                    radius: float=None, extra_part: str=None,
                    scale=None,
                    shape_direction=None,
                    shape_preset=None):
    return create_joint(core_name=core_name, matrix=matrix,
                        naming_convention=naming_convention,
                        rig_element=RigElement.SKIN_JOINT, parent=parent,
                        shape_type=shape_type, side=side, radius=radius,
                        extra_part=extra_part, scale=scale,
                        shape_direction=shape_direction,
                        shape_preset=shape_preset)


def create_base_joint(core_name: str=DefaultNames.JOINT,
                    matrix: List[float]=None,
                    naming_convention: NamingConvention=None,
                    parent: Transform=None,
                    shape_type: MayaShape=None,
                    side=None,
                    radius: float=None, extra_part: str=None,
                    scale=None,
                    shape_direction=None,
                    shape_preset=None):
    return create_joint(core_name=core_name, matrix=matrix,
                        naming_convention=naming_convention,
                        rig_element=RigElement.BASE_JOINT,  # specific
                        parent=parent,
                        shape_type=shape_type, side=side,
                        radius=radius,
                        extra_part=extra_part, scale=scale,
                        shape_direction=shape_direction,
                        shape_preset=shape_preset)


def create_fk_joint(core_name: str=DefaultNames.JOINT,
                    matrix: List[float]=None,
                    naming_convention: NamingConvention=None,
                    parent: Transform=None,
                    shape_type: MayaShape=None,
                    side=None,
                    radius: float=None, extra_part: str=None,
                    scale=None,
                    shape_direction=None,
                    shape_preset=None):
    return create_joint(core_name=core_name, matrix=matrix,
                        naming_convention=naming_convention,
                        rig_element=RigElement.FK_JOINT,  # specific
                        parent=parent,
                        shape_type=shape_type, side=side,
                        radius=radius,
                        extra_part=extra_part, scale=scale,
                        shape_direction=shape_direction,
                        shape_preset=shape_preset)


def create_ik_joint(core_name: str=DefaultNames.JOINT,
                    matrix: List[float]=None,
                    naming_convention: NamingConvention=None,
                    parent: Transform=None,
                    shape_type: MayaShape=None,
                    side=None,
                    radius: float=None, extra_part: str=None,
                    scale=None,
                    shape_direction=None,
                    shape_preset=None):
    return create_joint(core_name=core_name,
                        matrix=matrix,
                        naming_convention=naming_convention,
                        rig_element=RigElement.IK_JOINT,  # specific
                        parent=parent,
                        shape_type=shape_type,
                        side=side,
                        radius=radius,
                        extra_part=extra_part,
                        scale=scale,
                        shape_direction=shape_direction,
                        shape_preset=shape_preset)

def get_evenly_spaced_matrices_along_curve(
        amount: int, curve: Transform, ref_joint: Joint = None) -> list:
    """
    Create the queried amount of joints, evenly spaced along the given
    curve.
    Args:
        amount: amount of joint
        curve: reference curve
        ref_joint: joint to use as a reference to match for its
        orientation matrix and radius attribute.

    Returns:
        List of matrices
    """
    curve_length = pm.arclen(curve)

    if ref_joint:
        assert isinstance(ref_joint, pm.nt.Joint), (
            f'Expected a joint of type pm.nt.Joint, got: {ref_joint} of '
            f'type {type(ref_joint)}')
        origin_matrix = pm.xform(ref_joint, q=True, ws=True, matrix=True)
    else:
        origin_matrix = MAYA_IDENTITY

    # Calculate the parameter interval between the points
    param_interval = curve_length / (amount - 1)

    # Iterate through the points and get their coordinates
    matrices = []
    for i in range(amount):
        # Calculate the parameter value for the current point
        parameter = i * param_interval / curve_length

        # Get the position of the point on the curve at the given parameter
        point = pm.pointOnCurve(curve, parameter=parameter, position=True)
        matrix = update_matrix_position(origin_matrix, point)
        matrices.append(matrix)
    return matrices


class MirrorPlane(Enum):
    X = 'YZ'
    Y = 'XZ'
    Z = 'XY'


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

        # Set matrix based on given plane, and whether to include behaviour or not.
        if across is 'XY':
            mtx[14] = t[2]  # set inverse of the Z translation

            # Set inverse of all rotation columns but for the one we've set translate to.
            if behaviour:
                mtx[0:9:4] = rx
                mtx[1:10:4] = ry

        elif across is 'YZ':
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