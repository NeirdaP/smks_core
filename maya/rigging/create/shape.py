import pymel.core as pm

from smks_core.maya.display import set_color
from smks_core.maya.nodes import NodeType

from smks_core.maya.rigging.constants import (DEFAULT_SCALE, DEFAULT_AIM_AXIS,
                                              DEFAULT_TRANSFORM_TYPE,
                                              DEFAULT_CONTROLLER)
from smks_core.maya.rigging.curve_tools import set_lib_curve_direction
from smks_core.maya.rigging.shapes.presets.controller import (
    ShapePresetController)

from smks_core.maya.shapes import SHAPE_TYPES, scale_shapes


def create_curve_shape(shape_dict: dict, transform=DEFAULT_TRANSFORM_TYPE,
                       shape_direction=DEFAULT_AIM_AXIS, scale=DEFAULT_SCALE,
                       name='new_curve_shape#'):
    """Create a curve shape."""

    transform_name = f'{name}_tmp'

    shape_name = f'{name}Shape'
    override_color = shape_dict.pop('overrideColor', None)
    line_width = shape_dict.pop('lineWidth', None)

    tmp_transform = pm.curve(name=transform_name, **shape_dict)
    set_lib_curve_direction(tmp_transform, shape_direction)

    scale_shapes(tmp_transform, scale)
    # shapes = pm.listRelatives(tmp_transform, c=True, shapes=True)
    shapes = tmp_transform.getShapes()
    pm.parent(tmp_transform.getShapes(), transform, relative=True, s=True)
    for s, shape in enumerate(shapes):
        if override_color:
            set_color(shape, override_color)
        shapes[s] = pm.rename(shape, shape_name)
    pm.select(clear=True)
    pm.delete(tmp_transform)

    return shapes


def create_surface_shape(shape, shape_preset, scale=DEFAULT_SCALE):
    nodes_dict = {'sphere': 'makeNurbSphere'}
    shape_preset_low = shape_preset.lower()
    if shape_preset_low not in nodes_dict:
        raise NameError(f"Preset '{shape_preset}' has no definition in "
                        f"nodes_dict ({nodes_dict}).")
    node_name = nodes_dict.get(shape_preset_low)

    make_node = pm.createNode(node_name, name='_'.join([shape.nodeName(),
                                                        node_name]))
    if hasattr(make_node, 'radius'):
        make_node.radius = max(scale)
    pm.connectAttr(make_node.outputSurface, shape.create)
    return make_node


def create_shape(shape_type, transform, shape_preset=DEFAULT_CONTROLLER,
                 shape_direction=DEFAULT_AIM_AXIS, scale=DEFAULT_SCALE,
                 name='new_shape#', line_width=-1):

    if shape_type not in SHAPE_TYPES:
        raise TypeError(f'Expected a shape_type {SHAPE_TYPES}, got: '
                        f'{shape_type}.')

    new_shapes = []

    shape_name = f'{name}Shape'
    # Get shape Amount (from shape_preset if nurbsCurve shape type si required)
    if 'nurbs' in shape_type and not shape_preset:
        raise ValueError(f"A shape preset is mandatory with '{shape_type}' "
                             f"shape type.")
    if shape_type == NodeType.NURBS_CURVE:
        shape_preset_controller = ShapePresetController()
        shape_dicts = shape_preset_controller.get_shape_dicts(shape_preset)
        if not shape_dicts:
            raise NameError(f'No shape_dict were found from shape_preset name:'
                            f' {shape_preset}')
        for i, shape_dict in enumerate(shape_dicts):
            shapes = create_curve_shape(shape_dict=shape_dict,
                                        transform=transform,
                                        shape_direction=shape_direction,
                                        scale=scale, name=f'{name}_{i + 1}')
            new_shapes.extend(shapes)
            for shape in shapes:
                shape.lineWidth.set(line_width)
    else:
        new_shape = pm.createNode(shape_type, p=transform, name=shape_name)
        new_shapes.append(new_shape)

    if shape_type == NodeType.NURBS_SURFACE:
        create_surface_shape(shape=new_shape, shape_preset=shape_preset,
                             scale=scale)
    return new_shapes


def create_axes_locator_shape(transform, scale=DEFAULT_SCALE):
    """
     Create and parent a triple coloured locator shape to given transform
     :param transform: transform that will be parent of the new shapes
     :type transform: pymel.core.nt.Transform
     :param scale: scale value
     :type scale: Tuple(int, int, int)
     :return: new shapes
     :rtype: list
     """
    color_dict = {'x': 'red', 'y': 'green', 'z': 'blue'}
    new_shapes = []
    for axis in 'xyz':
        new_axis_shapes = create_shape(shape_type='locator',
                                       transform=transform, scale=scale,
                                       name=f'{transform.shortName()}_{axis}')
        if len(new_axis_shapes) > 1:
            raise IndexError(f'Expected only one new_axis_shape, got '
                             f'{len(new_axis_shapes)}.')
        new_shape = new_axis_shapes[0]
        new_shape.localScale.set(0, 0, 0)
        pm.setAttr(f'{new_shape}.localScale{axis.upper()}', 1)
        set_color(new_shape, color_dict.get(axis))
        new_shapes.append(new_shape)
    return new_shapes
