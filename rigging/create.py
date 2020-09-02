"""Create Module."""
import logging
import maya.cmds as mc
from ..utils.maya import display, shapes as maya_shapes, lib as maya_lib
from . import shapes_lib_manager, curve_tools, lib as rig_lib


IDENTITY = list(maya_lib.IDENTITY)
DEFAULT_TRANSFORM_TYPE = str(rig_lib.DEFAULT_TRANSFORM_TYPE)
DEFAULT_DIRECTION = tuple(rig_lib.DEFAULT_DIRECTION)
SPACE = ' ' * 4


def create_transform(transform_type, name='new_transform#'):
    """Create a transform node with the given transform type and name."""
    new_transform = mc.createNode(transform_type, name=name)
    logging.debug('new_transform: {}'.format(new_transform))
    return new_transform


def create_group(name, children=[]):
    """Create a group with the given name and optionnal children parented."""
    new_group = create_transform(
        transform_type=DEFAULT_TRANSFORM_TYPE, name=name)

    valid_children = []
    if children:
        for child in children:
            if not mc.objExists(child):
                logging.warning(
                    "Given child name '{}' does not exist".format(child))
            else:
                if len(mc.ls(child)) > 1:
                    logging.warning(
                        "More than one child named '{}' has been found, "
                        "therefore Ignoring it.".format(child))
                else:
                    valid_children.append(child)

    if valid_children:
        valid_children_length = len(valid_children)
        children_length = len(children)
        if valid_children_length < children_length:
            logging.warning(
                "Only {}/{} valid children have been found from given children"
                " list.".format(valid_children_length, children_length))
        mc.parent(valid_children, new_group)
    else:
        logging.warning(
            'No valid children could be fround from given children list.')

    return new_group


def create_surface_shape(shape, shape_preset):
    nodes_dict = {
        'Sphere': 'makeNurbSphere',
        'sphere': 'makeNurbSphere',
    }
    if shape_preset not in nodes_dict:
        raise NameError("Preset '{}' has no definition in nodes_dict".format(
            shape_preset))
    node_name = nodes_dict.get(shape_preset)
    make_node = mc.createNode(node_name, name='_'.join([shape, node_name]))
    mc.connectAttr(
        '.'.join([make_node, 'outputSurface']),
        '.'.join([shape, 'create']))
    return make_node


def create_curve_shape(
        shape_dict={},
        transform=DEFAULT_TRANSFORM_TYPE,
        shape_direction=DEFAULT_DIRECTION,
        scale=(1,) * 3,
        name='new_curve_shape#'):
    """Create a curve shape."""
    logging.debug('{}shape_dict: {}'.format(SPACE * 3, shape_dict))
    logging.debug('{}shape_direction: {}'.format(SPACE * 3, shape_direction))
    logging.debug("{}mc.curve(name='{}', **{})".format(
        SPACE * 3, name, shape_dict))

    transform_name = '{}_tmp'.format(name)
    shape_name = '{}Shape'.format(name)
    override_color = shape_dict.pop('overrideColor', None)

    tmp_transform = mc.curve(name=transform_name, **shape_dict)
    crv_tools_instance = curve_tools.CurveTools()
    logging.debug('crv_tools_instance: {}'.format(crv_tools_instance))
    crv_tools_instance.set_lib_curve_direction(tmp_transform, shape_direction)

    logging.info('tmp_transform: {}'.format(tmp_transform))
    logging.info('scale: {}'.format(scale))
    maya_shapes.scale_shapes(tmp_transform, scale)
    shapes = mc.listRelatives(tmp_transform, c=True, shapes=True)
    logging.debug(
        '{}Parenting shapes ({}) to transform {}'.format(
            SPACE * 4, shapes, transform))
    logging.debug('{}shapes: {}'.format(SPACE * 4, shapes))
    logging.debug('{}transform: {}'.format(SPACE * 4, transform))
    shapes = mc.parent(shapes, transform, relative=True, s=True)
    for s, shape in enumerate(shapes):
        if override_color:
            display.set_color(shape, override_color)

        shapes[s] = mc.rename(shape, shape_name)
    mc.select(clear=True)
    mc.delete(tmp_transform)

    return shapes


def create_shape(
        shape_type,
        transform,
        shape_preset=rig_lib.DEFAULT_CONTROLLER,
        shape_direction=DEFAULT_DIRECTION,
        scale=(1,) * 3,
        name='new_shape#'):

    new_shapes = []

    shape_name = '{}Shape'.format(name)
    # Get shape Amount (from shape_preset if nurbsCurve shape type si required)
    if 'nurbs' in shape_type:
        logging.debug('{}shape_preset: {}'.format(SPACE, shape_preset))
        if not shape_preset:
            raise RuntimeError(
                "A shape preset is mandatory with '{}' shape type.".format(
                    shape_type))
    if shape_type == 'nurbsCurve':
        shape_dicts = shapes_lib_manager.get_shape_dicts(shape_preset)
        if not shape_dicts:
            raise RuntimeError(
                'No shape_dict were found from shape_preset name: {}'
                .format(shape_preset))
        logging.debug(
            '{}shape_dicts ({}):'.format(SPACE, len(shape_dicts)))
        for i, shape_dict in enumerate(shape_dicts):
            logging.debug('{}- {}'.format(SPACE * 2, shape_dict))
            shapes = create_curve_shape(
                shape_dict=shape_dict,
                transform=transform,
                shape_direction=shape_direction,
                scale=scale,
                name='{}_{}'.format(name, i + 1))
            new_shapes.extend(shapes)
    else:
        logging.debug(
            "{}mc.createNode('{}', p='{}', name='{}')".format(
                SPACE, shape_type, transform, shape_name))
        new_shape = mc.createNode(
            shape_type, p=transform, name=shape_name)
        logging.debug('{}new_shape: {}'.format(SPACE * 2, new_shape))
        new_shapes.append(new_shape)
    logging.debug('new_shapes: {}'.format(new_shapes))

    if shape_type == 'nurbsSurface':
        create_surface_shape(
            shape=new_shape,
            shape_preset=shape_preset)
    return new_shapes


def create_item(
        transform_type=DEFAULT_TRANSFORM_TYPE,
        shape_type=None,
        shape_preset=rig_lib.DEFAULT_CONTROLLER,
        shape_direction=DEFAULT_DIRECTION,
        ref_transform=None,
        matrix=list(IDENTITY),
        scale=(1,) * 3,
        name='new_item#'):

    # Log inputs ##############################################################
    logging.debug('-' * 80)
    logging.debug('transform_type: {}'.format(transform_type))
    logging.debug('shape_type: {}'.format(shape_type))
    logging.debug('shape_preset: {}'.format(shape_preset))
    logging.debug('shape_direction: {}'.format(shape_direction))
    logging.debug('ref_transform: {}'.format(ref_transform))
    logging.debug('matrix: {}'.format(matrix))
    logging.debug('scale: {}'.format(scale))
    logging.debug('name: {}'.format(name))
    logging.debug('-' * 80)
    ###########################################################################

    # Check inputs ############################################################
    if not transform_type and not ref_transform:
        raise RuntimeError(
            "Unable to create any shape without any specified transform_type "
            "or ref_transform.")

    if transform_type:
        if transform_type not in maya_lib.TRANSFORM_TYPES:
            valid_types = maya_lib.TRANSFORM_TYPES
            logging.debug('Valid types are:')
            for valid_type in valid_types:
                logging.debug('{}- {}'.format(SPACE, valid_type))
            raise RuntimeError(
                "specified transform_type '{}' is not valid.".format(
                    transform_type))
    if shape_type:
        if shape_type not in maya_lib.SHAPE_TYPES:
            valid_types = maya_lib.SHAPE_TYPES
            logging.debug('Valid types are:')
            for valid_type in valid_types:
                logging.debug('{}- {}'.format(SPACE, valid_type))
            raise RuntimeError(
                "specified shape_type '{}' is not valid. Valid types are: '{}"
                .format(shape_type, valid_types))
    ###########################################################################

    mc.undoInfo(openChunk=True)
    # Log inputs ##############################################################
    transform = ''
    try:
        # Create transform ####################################################
        if transform_type and matrix:
            transform = create_transform(
                transform_type=transform_type, name=name)
            length = len(matrix)
            if length != 16:
                raise RuntimeError(
                    'matrix had invalid size {}'.format(length))
            mc.xform(transform, ws=True, matrix=matrix)
            logging.debug(
                'succesfully created transform: {}'.format(transform))
        elif ref_transform:
            transform = str(ref_transform)
        logging.debug('transform: {}'.format(transform))
        #######################################################################

        # Create Shapes #######################################################
        shapes = []
        if shape_type and transform:
            logging.debug(
                "{}Adding shape(s) of type '{}' to transform '{}'...".format(
                    SPACE * 3, shape_type, transform))
            logging.debug(
                "{}shape_preset: '{}'".format(SPACE * 4, shape_preset))
            logging.debug(
                "{}shape_direction: '{}'".format(SPACE * 4, shape_direction))
            logging.debug("{}scale: '{}'".format(SPACE * 4, scale))
            logging.debug("{}transform: '{}'".format(SPACE * 4, transform))
            shapes.append(
                create_shape(
                    shape_type,
                    transform=transform,
                    shape_preset=shape_preset,
                    shape_direction=shape_direction,
                    scale=scale,
                    name=transform))
        logging.debug('shapes:')
        [logging.debug('{}- {}'.format(SPACE, s)) for s in shapes]
        #######################################################################
    finally:
        mc.undoInfo(closeChunk=True)

    return transform


def create_items(
        transform_type=DEFAULT_TRANSFORM_TYPE,
        shape_type=None,
        shape_preset=rig_lib.DEFAULT_CONTROLLER,
        shape_direction=DEFAULT_DIRECTION,
        ref_transforms=[],
        matrices=[list(IDENTITY), ],
        scale=(1,) * 3,
        name='new_item#'):
    """Create Items."""
    # Log inputs ##############################################################
    logging.debug('-' * 80)
    logging.debug('transform_type: {}'.format(transform_type))
    logging.debug('shape_type: {}'.format(shape_type))
    logging.debug('shape_preset: {}'.format(shape_preset))
    logging.debug('shape_direction: {}'.format(shape_direction))
    logging.debug('ref_transforms: {}'.format(ref_transforms))
    logging.debug('matrices: {}'.format(matrices))
    logging.debug('scale: {}'.format(scale))
    logging.debug('name: {}'.format(name))
    logging.debug('-' * 80)
    ###########################################################################

    transforms = []
    if transform_type and matrices:
        logging.debug(
            'matrices provided and no ref transform. Using matrices...')
        for matrix in matrices:
            transform = create_item(
                transform_type=transform_type,
                shape_type=shape_type,
                shape_preset=shape_preset,
                shape_direction=shape_direction,
                scale=scale,
                ref_transform='',
                matrix=matrix,
                name=name,
            )
            transforms.append(transform)
    elif ref_transforms and not matrices:
        logging.debug(
            'ref transforms provided. Using ref transforms...')
        for ref_transform in ref_transforms:
            transforms.append(ref_transform)

    logging.debug('transforms: {}'.format(transforms))
    return transforms


def create_preset_curve(
        shape_preset=rig_lib.DEFAULT_CONTROLLER,
        transform_type=DEFAULT_TRANSFORM_TYPE,
        shape_direction=DEFAULT_DIRECTION,
        scale=(1,) * 3,
        name='new_preset_curve#'):
    """Create a controller using create_item function."""
    # Log inputs ##############################################################
    logging.debug('-' * 80)
    logging.debug('shape_preset: {}'.format(shape_preset))
    logging.debug('transform_type: {}'.format(transform_type))
    logging.debug('shape_direction: {}'.format(shape_direction))
    logging.debug('scale: {}'.format(scale))
    logging.debug('name: {}'.format(name))
    logging.debug('-' * 80)
    ###########################################################################
    preset_curve = create_item(
        transform_type=transform_type,
        shape_type='nurbsCurve',
        shape_preset=shape_preset,
        shape_direction=shape_direction,
        scale=scale,
        ref_transform=None,
        matrix=list(IDENTITY),
        name=name)
    return preset_curve
