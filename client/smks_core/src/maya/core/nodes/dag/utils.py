# Maya
from __future__ import annotations

import pprint

from maya import cmds, mel
from maya.api import OpenMaya as om

# Core - Exception
from smks_core.src.exceptions import TransformError, NoShapeError

# Core - Utils
from smks_core.src.smks_utils.colors import Color, AxisColor
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.maths import Vector3, AXES
from smks_core.src.smks_utils.python import check_type

# Core - Maya - Defaults
from smks_core.src.maya.core.defaults import (DEFAULT_AIM_AXIS,
                                              DEFAULT_UP_AXIS,
                                              DEFAULT_ALWAYS_DRAW_ON_TOP_STATE,
                                              DEFAULT_CONTROLLER)

# Core - Maya - Nodes
from smks_core.src.maya.core.nodes.naming.utils import resolve_shape_name

# Core - Maya - Nodes
from smks_core.src.maya.core.nodes.attributes import set_attribute
from smks_core.src.maya.core.nodes.exceptions import MayaNodeTypeError
from smks_core.src.maya.core.nodes.naming.homonyms import check_homonyms
from smks_core.src.maya.core.nodes.type_utils import get_node_type
from smks_core.src.maya.core.nodes.node_types import (check_maya_type,
                                                      get_maya_type)

# Local Imports
from .built_dag_node import BuiltDagNode
from .constants import DEFAULT_SCALE
from .shapes.color_utils import set_color_index, check_color_format
from .shapes.nurbs_curves.presets import ShapePreset
from .shapes.nurbs_curves.presets.utils import get_shape_dicts
from .shapes.utils import get_transform_shapes
from .transforms.enums import MayaXform
from .shapes.constants import (SHAPE_TYPES, DEFORMABLE_TYPES, COMPONENT_NAMES,
                               DEFAULT_LINE_WIDTH)
from .shapes.enums import MayaShapeType
from .shapes.nurbs_curves.presets.constants import (AXIS_TO_ROTATION_DICT,
                                                    DEFAULT_ORIENTATION)
from .transforms.utils import get_local_matrix


def get_anims_controllers() -> list[str]:
    """
    Returns:
        A list of every transform or joint node which name ends with "_anim".
    """
    return cmds.ls('*_anim',
                   type=(MayaXform.TRANSFORM.value, MayaXform.JOINT.value))


def validate_inputs(rig_dag_type, transform_type, parent):
    if not rig_dag_type and not transform_type and not parent:
        raise TransformError(f'Expected either a rig_dag_type, a '
                             f'transform_type or a parent, got: '
                             f'{transform_type}, {parent}.')


def validate_transform(transform: str):
    """Make sure that the created transform is one of the expected types"""
    assert cmds.objectType(transform) in (MayaXform.TRANSFORM.value,
                                          MayaXform.JOINT.value)


def get_shape_atomic_components(shape: str):
    """Get Shape Atomic Component."""

    if not check_homonyms(shape):
        return []

    object_type = cmds.objectType(shape)
    if not object_type in DEFORMABLE_TYPES:
        raise MayaNodeTypeError(f'Expected a shape, got: {shape} of type: '
                                f'{object_type}.')
    component_name = COMPONENT_NAMES.get(object_type)
    if not component_name:
        raise TypeError(f'No component_name could be found for object_type: '
                        f'{object_type}')

    pattern = f'{shape}.{component_name}'

    atomic_components = cmds.ls(pattern, fl=True)
    return atomic_components


def get_atomic_components(items: list[str]) -> list[str]:
    """
    Get Atomic Components.

    returns a list of atomic components:
        - vertices (mesh),
        - lattice points (lattice),
        - control vert (nurbs)
    from selected items (which can be components or objects)
    """
    check_type(items, (list, tuple), 'items')
    # Convert Items into vertices
    stored_selection = cmds.ls(sl=True)

    if not items:
        raise RuntimeError('No items provided to get atomic components from.')

    plural = 's' if len(items) > 1 else ''
    import logging
    atomic_components = []
    for item in items:
        item = str(item)
        if '.' in item:
            cmds.select(item, replace=True)
            if '.e' in item or '.f' in item:
                mel.eval('ConvertSelectionToVertices;')
            atomic_components.extend(cmds.ls(sl=True, fl=True))
            cmds.select(clear=True)
        else:
            # item_type = pm.objectType(item)
            if get_node_type(item) in MayaXform:
                shapes = cmds.listRelatives(
                    item, shapes=True, fullPath=True, noIntermediate=True)
                for shape in shapes:
                    shape_type = cmds.objectType(shape)
                    if not shape_type in SHAPE_TYPES:
                        raise MayaNodeTypeError('Expected shape type of '
                                                f'type: {SHAPE_TYPES}, '
                                                f'got: {shape_type}.')
                    if shape_type == 'locator':
                        atomic_components.append(item)
                    else:
                        atomic_components.extend(
                            get_shape_atomic_components(shape))
            else:
                atomic_components.extend(get_shape_atomic_components(item))

    atomic_components_list = []
    for component in atomic_components:
        if component not in atomic_components_list:
            atomic_components_list.append(component)

    cmds.select(stored_selection, replace=True)
    LOGGER.setLevel(logging.INFO)
    return atomic_components


def scale_shapes(transform: str, scale: Vector3):
    """Scale Shapes."""
    if not cmds.objExists(transform):
        raise RuntimeError(f"Given item {transform} doesn't exist")
    components = get_atomic_components([transform])
    cmds.select(clear=True)
    # cmds.scale(components, *scale)
    cmds.xform(components, scale=scale)



def rotate_shapes(item, rotation: Vector3=(0, 0, 0)):
    """Rotate Shapes."""
    components = get_atomic_components([item])
    cmds.xform(components, rotation=rotation)


def set_lib_curve_direction(transform: str, direction):
    """Set lib curve direction."""
    assert cmds.objectType(transform) in (MayaXform.TRANSFORM.value,
                                          MayaXform.JOINT.value)
    LOGGER.debug(f'direction: {direction}')
    rotation_dict = AXIS_TO_ROTATION_DICT
    LOGGER.debug(f'rotation_dict: {rotation_dict}')
    rotation = AXIS_TO_ROTATION_DICT.get(tuple(direction), DEFAULT_ORIENTATION)
    LOGGER.debug(f'Rotating shapes of rotation value: {rotation} ...')
    rotate_shapes(item=transform, rotation=rotation)


def create_surface_shape(shape, shape_preset, scale):
    NotImplemented()


def list_incomming_connections(attribute: str) -> list[str]:
    return cmds.listConnections(attribute, s=True, d=False, p=True)


def break_connections(attribute: str):
    connections = list_incomming_connections(attribute)
    LOGGER.info(f'{attribute} {connections=}')

    if connections:
        LOGGER.warning(f'{attribute} has {len(connections)} incoming '
                       f'connections. Disconnecting them.')
        for connection in connections:
            cmds.disconnectAttr(connection, attribute)

    connections = list_incomming_connections(attribute)
    LOGGER.info(f'{attribute} {connections=}')


def _nodes_are_joints(nodes: list[str]):
    return all([cmds.objectType(_) == MayaXform.JOINT.value for _ in nodes])


def set_inverse_scale(transform: str, parent: str, inverse_scale: bool):
    nodes_are_joints = _nodes_are_joints([transform, parent])
    if inverse_scale and nodes_are_joints:
        try:
            cmds.connectAttr(f"{parent}.scale",
                             f"{transform}.inverseScale")
        except Exception as e:
            LOGGER.warning(str(e))

    if not inverse_scale and nodes_are_joints:
        break_connections(f"{transform}.inverseScale")


def get_selected_joints() -> list[str]:
    """Return selected items of type joint."""
    return cmds.ls(sl=True, type=MayaXform.JOINT.value)


def get_lookat_matrix(center, aim_target_position, up_target_position,
                      aim_axis=DEFAULT_AIM_AXIS, up_axis=DEFAULT_UP_AXIS):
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
    """

    # matrix = list(IDENTITY)
    nodes = []
    if not aim_target_position:
        aim_target_position = [c + aim_axis[i] for i, c in enumerate(center)]

    if not up_target_position:
        up_target_position = [c + up_axis[i] for i, c in enumerate(center)]

    settings = (('center', center),
                ('aim', aim_target_position),
                ('up', up_target_position))
    for name, position in settings:
        node = cmds.createNode(MayaXform.TRANSFORM.value,
                             name=f'lookat_{name}_tmp')
        shape = cmds.createNode(MayaShapeType.LOCATOR.value, parent=node,
                              name=f'lookat_{name}_tmpShape')
        cmds.xform(node, ws=True, t=position)
        nodes.append(node)
    center_object, aim_object, up_object = nodes

    cmds.aimConstraint(aim_object,
                     center_object,
                     aimVector=aim_axis,
                     upVector=up_axis,
                     worldUpType='object',
                     worldUpObject=up_object)
    matrix = cmds.xform(center_object, q=True, ws=True, matrix=True)

    cmds.delete(nodes)

    return matrix


def transform_point(obj_name: str, point, axis, translation_amount):
    """
    Function to transform a point along given axis.
    Args:
        obj_name:
        point:
        axis:
        translation_amount:

    Returns:

    """
    # Get the local transformation matrix of the object
    matrix = get_local_matrix(obj_name)

    # Convert the matrix to an MMatrix
    matrix_obj = om.MMatrix(matrix)
    axis = om.MVector(axis)

    # Create a translation matrix along the axis
    translation_matrix = om.MMatrix()
    translation_matrix.setElement(3, 0, translation_amount * axis.x)
    translation_matrix.setElement(3, 1, translation_amount * axis.y)
    translation_matrix.setElement(3, 2, translation_amount * axis.z)

    # Multiply the matrices
    result_matrix = matrix_obj * translation_matrix
    print('matrix_obj: ')
    pprint.pprint(matrix_obj)

    print('translation_matrix: ')
    pprint.pprint(translation_matrix)

    print('result_matrix: ')
    pprint.pprint(result_matrix)

    # Extract the result as a list
    result_matrix_list = list(result_matrix)
    print('result_matrix_list: ')
    pprint.pprint(result_matrix_list)

    # Apply the transformation to the point
    transformed_point = cmds.pointPosition(point, world=False)
    cmds.xform(point, translation=transformed_point, matrix=result_matrix_list,
               worldSpace=False)


def create_curve_shape(shape_dict: dict,
                       transform: str,
                       shape_direction=DEFAULT_AIM_AXIS,
                       scale=DEFAULT_SCALE,
                       name: str='new_curve#',
                       always_on_top: bool=DEFAULT_ALWAYS_DRAW_ON_TOP_STATE,
                       line_width: float=DEFAULT_LINE_WIDTH,
                       dry: bool=False) -> str:
    """
    Create a curve shape
    Args:
        shape_dict:
        transform:
        shape_direction:
        scale:
        name:
        always_on_top:
        line_width:
        dry:

    Returns:
    """
    shape_name = resolve_shape_name(name)

    if dry:
        return shape_name

    _line_width = shape_dict.pop('lineWidth', None)  # remove lindWidth data
    override_color = shape_dict.pop('overrideColor', None)
    override_color_rgb = shape_dict.pop('overrideColorRGB', None)
    override_rgb_colors = shape_dict.pop('overrideRGBColors', None)
    override_enabled = shape_dict.pop('overrideEnabled', None)

    tmp_transform_name = cmds.curve(name=f'{name}_tmp', **shape_dict)
    set_lib_curve_direction(tmp_transform_name, shape_direction)
    scale_shapes(tmp_transform_name, scale)
    tmp_shapes = get_shapes_from_transform(tmp_transform_name)

    shapes = parent_shapes_to_transform(tmp_shapes, transform)

    delete_tmp_transform(tmp_transform_name)

    assert len(shapes) == 1
    shape = shapes[0]

    if override_color:
        set_dag_nod_shape_color(shape, override_color)
    if override_color_rgb:
        set_dag_nod_shape_color(shape, Color(*override_color_rgb))
    if always_on_top:
        # cmds.setAttr(f'{shape}.alwaysDrawOnTop', always_on_top)
        set_draw_on_top(shape, always_on_top)
    if line_width is not None:
        # cmds.setAttr(f'{shape}.lineWidth', line_width)
        set_line_width(shape, line_width)
    return cmds.rename(shape, shape_name)  # return renamed shape.


def create_axes_locator_shape(transform: str,
                              scale: Vector3=DEFAULT_SCALE,
                              dry: bool=False) -> BuiltDagNode:
    """
    Create and parent a triple coloured locator shape to given transform
    Args:
        transform: transform that will be the parent of the new shapes.
        scale: scale value
        dry: Set to True to only return shape names without creating them.
        Defaults to False.

    Returns:
        new shapes
    """
    new_shapes = []
    for axis in AXES:
        name = f'{transform}_{axis}'

        result = create_shape(shape_type=MayaShapeType.LOCATOR,
                              transform=transform, scale=scale,
                              name=name, dry=dry)
        if len(result.shapes) > 1:
            raise IndexError(f'Expected only one new_axis_shape, got '
                             f'{result.shapes=}.')
        new_shape = result.shapes[0]

        if not dry:
            set_attribute(new_shape, "localScale", Vector3(0, 0, 0))
            set_attribute(new_shape, f"localScale{axis.upper()}", 1)
            color = AxisColor[axis.upper()].value
            set_dag_nod_shape_color(new_shape, color)
        new_shapes.append(new_shape)
    return BuiltDagNode(transform=transform, shapes=new_shapes)


def get_shapes_from_transform(transform: str) -> list[str]:
    return cmds.listRelatives(transform, c=True, shapes=True)


def parent_shapes_to_transform(shapes: list[str], transform: str) -> list[str]:
    check_maya_type(transform, [MayaXform.TRANSFORM, MayaXform.JOINT])
    for shape in shapes:
        check_maya_type(shape, list(MayaShapeType))

    # Check
    previous_shapes = cmds.listRelatives(transform, s=True, c=True)
    if previous_shapes:
        amount = len(previous_shapes)
        LOGGER.debug(f'{transform=} currently has: {amount} shapes: '
                    f'{previous_shapes=}')

    cmds.select(clear=True)
    return cmds.parent(shapes, transform, relative=True, s=True)


def delete_tmp_transform(tmp_transform_name: str):
    check_type(tmp_transform_name, str, 'tmp_transform_name')
    cmds.select(clear=True)
    cmds.delete(tmp_transform_name)


def create_shape(shape_type: MayaShapeType,
                 transform: str,
                 shape_preset: ShapePreset=DEFAULT_CONTROLLER,
                 shape_direction: Vector3=DEFAULT_AIM_AXIS,
                 scale: Vector3=DEFAULT_SCALE,
                 name='new_shape#',
                 always_on_top: bool=DEFAULT_ALWAYS_DRAW_ON_TOP_STATE,
                 line_width: float=DEFAULT_LINE_WIDTH,
                 dry: bool=False) -> BuiltDagNode:

    new_shape = None
    new_shapes = []

    if shape_type is MayaShapeType.NURBS_CURVE:
        if not shape_preset:
            raise ValueError(f"A shape preset is mandatory with '{shape_type}'"
                             f" shape type.")
        shape_dicts = get_shape_dicts(shape_preset)
        if not shape_dicts:
            raise NameError(f'No shape_dict were found from shape_preset name:'
                            f' {shape_preset}')
        for i, shape_dict in enumerate(shape_dicts):
            shapes = create_curve_shape(shape_dict=shape_dict,
                                        transform=transform,
                                        shape_direction=shape_direction,
                                        scale=scale,
                                        always_on_top=always_on_top,
                                        line_width=line_width,
                                        name=f'{name}_{i + 1}',
                                        dry=dry)
            if dry:
                new_shapes.append(shapes)
            else:
                pymel_shapes = cmds.ls(shapes, type=shape_type.value)
                assert pymel_shapes, (f'Expected pymel_shapes, got: '
                                      f'{pymel_shapes=}.')
                new_shapes.extend(pymel_shapes)

    else:
        shape_name = f'{name}Shape'
        if dry:
            new_shapes.append(shape_name)
        else:
            new_shape = cmds.createNode(shape_type.value, p=transform,
                                        name=shape_name)
            new_shapes.append(new_shape)

    if new_shape and shape_type is MayaShapeType.NURBS_SURFACE:
        create_surface_shape(shape=new_shape, shape_preset=shape_preset,
                             scale=scale)
    return BuiltDagNode(transform=transform, shapes=new_shapes)


def get_shapes_from_node_type(node: str) -> list[str]:
    """
    Args:
        node: maya node to get shapes from.

    Returns:
        List of shape names

    Raises:
        MayaNodeTypeError: if node is neither a transform nor a shape.
        NoShapeError: if not shape target could be identified from node.
    """
    node_type = get_maya_type(node)

    if node_type in (MayaXform.TRANSFORM, MayaXform.JOINT):
        shapes = get_transform_shapes(node)
    elif node_type in MayaShapeType:
        shapes = [node]
    else:
        raise MayaNodeTypeError('Expected either a geometry transform or a '
                                f'shape, got: {node_type}.')

    if not shapes:
        raise NoShapeError(f'Expected shapes from node {node}, got: {shapes}')
    return shapes


def set_dag_nod_shape_color(item: str, color: int | Color):
    color_targets = get_shapes_from_node_type(item)
    for target in color_targets:
        target_name = target
        if isinstance(color, int):
            set_color_index(target_name, color)
        elif isinstance(color, Color):
            set_color_rgb(target_name, color)
        else:
            raise ValueError('Expected either an int or a Color instance, '
                             f'got: {color} of type: {type(color)}')


def set_color_rgb(node: str, color: Color):
    check_color_format(color)
    cmds.setAttr(f'{node}.overrideEnabled', 1)
    cmds.setAttr(f'{node}.overrideRGBColors', True)
    cmds.setAttr(f'{node}.overrideColorRGB', *color.as_float)


def set_draw_on_top(shape: str, state: bool):
    cmds.setAttr(f'{shape}.alwaysDrawOnTop', state)


def set_line_width(shape: str, value: float):
    cmds.setAttr(f'{shape}.lineWidth', value)
