from typing import List, Tuple, Union

from pymel import core as pm
from pymel.core.datatypes import Vector
from pymel.core.nodetypes import Transform, Joint

from smks_core.src.logging import LOGGER
from smks_core.src.maya.enums import MayaSide
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.naming_conventions.naming_convention import (
    NamingConvention)
from smks_core.src.maya.nodes.attributes.set.cmds import set_joint_radius
from smks_core.src.maya.nodes.create import dag_node
from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.xforms.api.vectors import get_facing_ratios
from smks_core.src.maya.nodes.xforms.cmds import (update_matrix_position,
                                                  get_world_position,
                                                  check_joint_rotations_are_null,
                                                  reset_xform,
                                                  get_world_matrix)
from smks_core.src.maya.nodes.xforms.constants import MAYA_IDENTITY

from smks_core.src.maya.maths.pymel import get_end_position
from smks_core.src.maya.nodes.xforms.enums import RotateOrder, MirrorPlane
from smks_core.src.maya.rigging.constants import DEFAULT_SCALE
from smks_core.src.maya.nodes.naming.enums import DefaultNames
from smks_core.src.maya.nodes.rigging.enums import RigDagType
from smks_core.src.maya.rigging.joints import (set_joint_side)
from smks_core.src.python.lists import is_empty_list_of_lists
from smks_core.src.python.maths.constants import AXES

from smks_core.src.python.maths.tools import (similar_float_lists)
from smks_core.src.python.maths.vectors.utils import (get_max_distance,
                                                      get_coordinates_average)
from smks_core.src.python.object_types import check_type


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


def get_pivots_size(items: List):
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


def set_limits(item: Union[str, Transform],
               channel: str,
               settings: Union[Tuple, List]):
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


def create_transform(core_name=DefaultNames.TRANSFORM,
                     rig_dag_type: RigDagType=RigDagType.TRANSFORM,
                     matrix=None,
                     naming_convention=DEFAULT_NAMING_CONVENTION, parent=None,
                     side=None, scale=None):
    """
    UNUSED? TODO - DELETE?
    Return a new joint item with a suffix _skin
    """
    name = naming_convention.get_name(core_name, rig_dag_type, side=side)
    return dag_node(name=name, rig_dag_type=rig_dag_type, matrix=matrix,
                    parent=parent, scale=scale)


def create_group(core_name: str,
                 rig_dag_type: RigDagType=RigDagType.GROUP,
                 matrix=MAYA_IDENTITY,
                 naming_convention=DEFAULT_NAMING_CONVENTION,
                 extra_part=None,
                 parent=None,
                 side=None,
                 scale=DEFAULT_SCALE):
    """
    Return a new joint item with a suffix _skin
    """
    if core_name is None:
        core_name = DefaultNames.GROUP
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=rig_dag_type, side=side,
                                      extra_part=extra_part)
    return dag_node(name=name, rig_dag_type=rig_dag_type, matrix=matrix,
                    parent=parent, scale=scale)



def create_joint(core_name: str=DefaultNames.JOINT,
                 matrix: List[float]=None,
                 naming_convention: NamingConvention=DEFAULT_NAMING_CONVENTION,
                 rig_dag_type: RigDagType=RigDagType.JOINT,
                 parent: Transform=None,
                 shape_type: MayaShapeType=None,
                 side=None,
                 radius: float=1.0,
                 rotate_order: RotateOrder=RotateOrder.XYZ,
                 extra_part: str=None,
                 scale=None,
                 shape_direction=None,
                 shape_preset=None,
                 inverse_scale: bool=True):
    """
    Return a new joint item with a suffix _skin
    Args:
        core_name:
        matrix:
        naming_convention:
        rig_dag_type:
        parent:
        shape_type:
        side:
        radius:
        rotate_order: Optional rotate order (defaults to xyz)
        extra_part:
        scale:
        shape_direction:
        shape_preset:
        inverse_scale: Set to False if you don't want the parent's
        scale attribute to be connected into the new joint's scale attribute
        (which is Maya default behavior if parent is a joint).

    Returns:
        Newly created joint

    Raises:
        ValueError: If newly created joint's rotation is not 0, 0, 0.
    """
    if side is None:
        side = MayaSide.CENTER

    check_type(side, str)
    check_type(naming_convention, NamingConvention, 'naming_convention')

    name = naming_convention.get_name(core_name=core_name,
                                      item_type=rig_dag_type,
                                      extra_part=extra_part, side=side)
    new_joint = dag_node(name=name,
                         rig_dag_type=rig_dag_type,
                         parent=parent,
                         shape_type=shape_type,
                         matrix=matrix,
                         scale=scale,
                         shape_direction=shape_direction,
                         shape_preset=shape_preset,
                         rotate_order=rotate_order,
                         inverse_scale=inverse_scale)

    joint_name =f'{new_joint}'
    reset_xform(joint_name, t=False, r=True, s=False)

    check_joint_rotations_are_null(joint_name)
    set_joint_radius(f'{new_joint}', radius)
    set_joint_side(new_joint, side)
    return new_joint


def create_skin_joint(core_name: str=DefaultNames.JOINT,
                      matrix: List[float]=None,
                      naming_convention: NamingConvention=None,
                      parent: Transform=None,
                      shape_type: MayaShapeType=None,
                      side=None,
                      radius: float=None,
                      rotate_order: RotateOrder=RotateOrder.XYZ,
                      extra_part: str=None,
                      scale=None,
                      shape_direction=None,
                      shape_preset=None,
                      inverse_scale=True):
    return create_joint(core_name=core_name, matrix=matrix,
                        naming_convention=naming_convention,
                        rig_dag_type=RigDagType.SKIN_JOINT, parent=parent,
                        shape_type=shape_type, side=side, radius=radius,
                        rotate_order=rotate_order,
                        extra_part=extra_part, scale=scale,
                        shape_direction=shape_direction,
                        shape_preset=shape_preset,
                        inverse_scale=inverse_scale)


def create_base_joint(core_name: str=DefaultNames.JOINT,
                      matrix: List[float]=None,
                      naming_convention: NamingConvention=None,
                      parent: Transform=None,
                      shape_type: MayaShapeType=None,
                      side=None,
                      radius: float=1.0,
                      rotate_order: RotateOrder=RotateOrder.XYZ,
                      extra_part: str=None,
                      scale=None,
                      shape_direction=None,
                      shape_preset=None,
                      inverse_scale: bool=True):
    return create_joint(core_name=core_name, matrix=matrix,
                        naming_convention=naming_convention,
                        rig_dag_type=RigDagType.BASE_JOINT,  # specific
                        parent=parent,
                        shape_type=shape_type, side=side,
                        radius=radius,
                        rotate_order=rotate_order,
                        extra_part=extra_part, scale=scale,
                        shape_direction=shape_direction,
                        shape_preset=shape_preset,
                        inverse_scale=inverse_scale)


def create_fk_joint(core_name: str=DefaultNames.JOINT,
                    matrix: List[float]=None,
                    naming_convention: NamingConvention=None,
                    parent: Transform=None,
                    shape_type: MayaShapeType=None,
                    side=None,
                    radius: float=None, extra_part: str=None,
                    rotate_order: RotateOrder=RotateOrder.XYZ,
                    scale=None,
                    shape_direction=None,
                    shape_preset=None,
                    inverse_scale=True):
    return create_joint(core_name=core_name, matrix=matrix,
                        naming_convention=naming_convention,
                        rig_dag_type=RigDagType.FK_JOINT,  # specific
                        parent=parent,
                        shape_type=shape_type, side=side,
                        radius=radius,
                        rotate_order=rotate_order,
                        extra_part=extra_part, scale=scale,
                        shape_direction=shape_direction,
                        shape_preset=shape_preset,
                        inverse_scale=inverse_scale)


def create_ik_joint(core_name: str=DefaultNames.JOINT,
                    matrix: List[float]=None,
                    naming_convention: NamingConvention=None,
                    parent: Transform=None,
                    shape_type: MayaShapeType=None,
                    side=None,
                    radius: float=None, extra_part: str=None,
                    rotate_order: RotateOrder=RotateOrder.XYZ,
                    scale=None,
                    shape_direction=None,
                    shape_preset=None,
                    inverse_scale: bool=True):
    return create_joint(core_name=core_name,
                        matrix=matrix,
                        naming_convention=naming_convention,
                        rig_dag_type=RigDagType.IK_JOINT,  # specific
                        parent=parent,
                        shape_type=shape_type,
                        side=side,
                        radius=radius,
                        rotate_order=rotate_order,
                        extra_part=extra_part,
                        scale=scale,
                        shape_direction=shape_direction,
                        shape_preset=shape_preset,
                        inverse_scale=inverse_scale)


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


def get_closest_axis(item, ignore_axis=(0, 0, 0), target_world_axis=(0, 0, 1)):
    """
    return the axis that is:
    - the most aligned with given world_up_axis
    - AND different from ignore_axis.
    """
    LOGGER.info(f'item: {item}')
    LOGGER.info(f'ignore_axis: {ignore_axis}')
    LOGGER.info(f'target_world_axis: {target_world_axis}')

    matrix = pm.xform(item, q=True, m=True, ws=True)
    facing_ratios = get_facing_ratios(matrix, target_world_axis)

    up_axis_ratios = []
    for axis, ratio in zip(ignore_axis, facing_ratios):
        if axis:
            up_axis_ratios.append(0)
        else:
            up_axis_ratios.append(ratio)

    abs_ratios = [abs(_) for _ in up_axis_ratios]

    most_facing_value = max(abs_ratios)

    up_axis = []
    for ratio in up_axis_ratios:
        if abs(ratio) == most_facing_value:
            up_axis.append(ratio / abs(ratio))
        else:
            up_axis.append(0)
    return up_axis
