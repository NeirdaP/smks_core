import pymel.core as pm
from smks_core.logging import LOGGER, SPACE
from smks_core.utils.maya import SHAPE_TYPES
from smks_core.utils.maya import shapes as maya_shapes
from smks_core.rigging import DEFAULT_TRANSFORM_TYPE, DEFAULT_CONTROLLER
from smks_core.rigging import DEFAULT_AIM_AXIS
from smks_core.rigging import DEFAULT_SCALE
from smks_core.rigging import curve_tools
from smks_core.rigging import shapes_lib
from smks_core.utils.maya.display import set_color


def create_curve_shape(
        shape_dict={},
        transform=DEFAULT_TRANSFORM_TYPE,
        shape_direction=DEFAULT_AIM_AXIS,
        scale=DEFAULT_SCALE,
        name='new_curve_shape#'):
    """Create a curve shape."""
    LOGGER.debug('{}shape_dict: {}'.format(SPACE * 3, shape_dict))
    LOGGER.debug('{}shape_direction: {}'.format(SPACE * 3, shape_direction))
    LOGGER.debug("{}pm.curve(name='{}', **{})".format(
        SPACE * 3, name, shape_dict))

    transform_name = '{}_tmp'.format(name)

    LOGGER.debug('{}transform_name: {}'.format(SPACE * 3, transform_name))
    shape_name = '{}Shape'.format(name)
    override_color = shape_dict.pop('overrideColor', None)

    tmp_transform = pm.curve(name=transform_name, **shape_dict)
    curve_tools.set_lib_curve_direction(tmp_transform, shape_direction)

    LOGGER.debug('tmp_transform: {}'.format(tmp_transform))
    LOGGER.debug('scale: {}'.format(scale))
    maya_shapes.scale_shapes(tmp_transform, scale)
    # shapes = pm.listRelatives(tmp_transform, c=True, shapes=True)
    shapes = tmp_transform.getShapes()
    LOGGER.debug(
        '{}Parenting shapes ({}) to transform {}'.format(
            SPACE * 4, shapes, transform))
    LOGGER.debug('{}shapes: {}'.format(SPACE * 4, shapes))
    LOGGER.debug('{}transform: {}'.format(SPACE * 4, transform))
    pm.parent(tmp_transform.getShapes(), transform, relative=True, s=True)
    for s, shape in enumerate(shapes):
        if override_color:
            set_color(shape, override_color)
        shapes[s] = pm.rename(shape, shape_name)
    pm.select(clear=True)
    pm.delete(tmp_transform)

    return shapes


def create_surface_shape(shape, shape_preset, scale=DEFAULT_SCALE):
    nodes_dict = {
        'Sphere': 'makeNurbSphere',
        'sphere': 'makeNurbSphere',
    }
    if shape_preset not in nodes_dict:
        raise NameError("Preset '{}' has no definition in nodes_dict".format(
            shape_preset))
    node_name = nodes_dict.get(shape_preset)
    make_node = pm.createNode(node_name, name='_'.join([shape.nodeName(),
                                                        node_name]))
    if hasattr(make_node, 'radius'):
        make_node.radius = max(scale)
    pm.connectAttr(make_node.outputSurface, shape.create)
    return make_node


def create_shape(
        shape_type,
        transform,
        shape_preset=DEFAULT_CONTROLLER,
        shape_direction=DEFAULT_AIM_AXIS,
        scale=DEFAULT_SCALE,
        name='new_shape#',
        line_width=-1):

    if shape_type not in SHAPE_TYPES:
        raise TypeError('Expected a shape_type {}, got: {}'.format(
            SHAPE_TYPES, shape_type))

    new_shapes = []

    shape_name = '{}Shape'.format(name)
    # Get shape Amount (from shape_preset if nurbsCurve shape type si required)
    if 'nurbs' in shape_type:
        LOGGER.debug('{}shape_preset: {}'.format(SPACE, shape_preset))
        if not shape_preset:
            raise ValueError(
                "A shape preset is mandatory with '{}' shape type.".format(
                    shape_type))
    if shape_type == 'nurbsCurve':
        shape_dicts = shapes_lib.get_shape_dicts(shape_preset)
        if not shape_dicts:
            raise NameError(
                'No shape_dict were found from shape_preset name: {}'
                .format(shape_preset))
        LOGGER.debug(
            '{}shape_dicts ({}):'.format(SPACE, len(shape_dicts)))
        for i, shape_dict in enumerate(shape_dicts):
            LOGGER.debug('{}- {}'.format(SPACE * 2, shape_dict))
            shapes = create_curve_shape(
                shape_dict=shape_dict,
                transform=transform,
                shape_direction=shape_direction,
                scale=scale,
                name='{}_{}'.format(name, i + 1))
            new_shapes.extend(shapes)
            for shape in shapes:
                shape.lineWidth.set(line_width)
    else:
        LOGGER.debug(
            "{}pm.createNode('{}', p='{}', name='{}')".format(
                SPACE, shape_type, transform, shape_name))
        new_shape = pm.createNode(
            shape_type, p=transform, name=shape_name)
        LOGGER.debug('{}new_shape: {}'.format(SPACE * 2, new_shape))
        new_shapes.append(new_shape)
    LOGGER.debug('new_shapes: {}'.format(new_shapes))

    if shape_type == 'nurbsSurface':
        create_surface_shape(
            shape=new_shape,
            shape_preset=shape_preset,
            scale=scale
        )
    return new_shapes


def create_axes_locator_shape(
        transform,
        scale=DEFAULT_SCALE,
        # name='new_shape#'
):
    """
     Create and parent a triple coloured locator shape to given transform
     :param transform: transform that will be parent of the new shapes
     :type transform: pymel.core.nt.Transform
     :param scale: scale value
     :type scale: Tuple(int, int, int)
     :return: new shapes
     :rtype: list
     """
    color_dict = {
        'x': 'red',
        'y': 'green',
        'z': 'blue',
    }
    new_shapes = []
    for axis in 'xyz':
        new_axis_shapes = create_shape(
            shape_type='locator',
            transform=transform,
            scale=scale,
            name='{}_{}'.format(transform.shortName(), axis))
        if len(new_axis_shapes) > 1:
            raise IndexError(
                'Expected only one new_axis_shape, got {}'.format(
                    len(new_axis_shapes)))
        new_shape = new_axis_shapes[0]
        new_shape.localScale.set(0, 0, 0)
        pm.setAttr('{}.localScale{}'.format(new_shape, axis.upper()), 1)
        set_color(new_shape, color_dict.get(axis))
        new_shapes.append(new_shape)
    return new_shapes
