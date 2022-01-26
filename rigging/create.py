"""Create Module."""
from smks_core.logging import LOGGER, SPACE
# import maya.cmds as mc
import pymel.core as pm
from smks_core.utils.maya import display
from smks_core.utils.maya import shapes as maya_shapes
from smks_core.utils.maya import lib as maya_lib
from smks_core.rigging import curve_tools
from smks_core.rigging import lib as rig_lib
from smks_core.rigging import naming
from smks_core.rigging import shapes_lib_manager


IDENTITY = list(maya_lib.IDENTITY)
DEFAULT_TRANSFORM_TYPE = str(rig_lib.DEFAULT_TRANSFORM_TYPE)
DEFAULT_DIRECTION = tuple(rig_lib.DEFAULT_DIRECTION)
DEFAULT_NAMING_CONVENTION = naming.DEFAULT_NAMING_CONVENTION
DEFAULT_SCALE = (1,) * 3


def create_node(
        core_name, node_type, side=None, parent=None,
        naming_convention=DEFAULT_NAMING_CONVENTION):
    transform_types = {
        'group': 'transform',
        'joint': 'joint',
    }
    transform_type = transform_types.get(node_type)
    node_name = naming_convention.get_name(
        core_name=core_name, item_type=node_type, side=side)
    node = pm.createNode(transform_type, name=node_name, parent=parent)
    return node


def create_transform(transform_type, name='new_transform#', parent=None):
    """Create a transform node with the given transform type and name."""
    new_transform = pm.createNode(transform_type, name=name)
    LOGGER.debug('new_transform: {}'.format(new_transform))
    return new_transform


def create_group(name, children=[]):
    """Create a group with the given name and optionnal children parented."""
    new_group = create_transform(
        transform_type=DEFAULT_TRANSFORM_TYPE, name=name)

    valid_children = []
    if children:
        for child in children:
            if not pm.objExists(child):
                LOGGER.warning(
                    "Given child name '{}' does not exist".format(child))
            else:
                if len(pm.ls(child)) > 1:
                    LOGGER.warning(
                        "More than one child named '{}' has been found, "
                        "therefore Ignoring it.".format(child))
                else:
                    valid_children.append(child)

    if valid_children:
        valid_children_length = len(valid_children)
        children_length = len(children)
        if valid_children_length < children_length:
            LOGGER.warning(
                "Only {}/{} valid children have been found from given children"
                " list.".format(valid_children_length, children_length))
        pm.parent(valid_children, new_group)
    else:
        LOGGER.warning(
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
    make_node = pm.createNode(node_name, name='_'.join([shape, node_name]))
    pm.connectAttr(make_node.outputSurface, shape.create)
    return make_node


def create_curve_shape(
        shape_dict={},
        transform=DEFAULT_TRANSFORM_TYPE,
        shape_direction=DEFAULT_DIRECTION,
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
            display.set_color(shape, override_color)
        shapes[s] = pm.rename(shape, shape_name)
    pm.select(clear=True)
    pm.delete(tmp_transform)

    return shapes


def create_shape(
        shape_type,
        transform,
        shape_preset=rig_lib.DEFAULT_CONTROLLER,
        shape_direction=DEFAULT_DIRECTION,
        scale=DEFAULT_SCALE,
        name='new_shape#'):

    new_shapes = []

    shape_name = '{}Shape'.format(name)
    # Get shape Amount (from shape_preset if nurbsCurve shape type si required)
    if 'nurbs' in shape_type:
        LOGGER.debug('{}shape_preset: {}'.format(SPACE, shape_preset))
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
            shape_preset=shape_preset)
    return new_shapes


def create_item(
        transform_type=DEFAULT_TRANSFORM_TYPE,
        shape_type=None,
        shape_preset=rig_lib.DEFAULT_CONTROLLER,
        shape_direction=DEFAULT_DIRECTION,
        ref_transform=None,
        matrix=list(IDENTITY),
        scale=DEFAULT_SCALE,
        parent=None,
        name='new_item#'):

    # Log inputs ##############################################################
    LOGGER.debug('-' * 80)
    LOGGER.debug('transform_type: {}'.format(transform_type))
    LOGGER.debug('shape_type: {}'.format(shape_type))
    LOGGER.debug('shape_preset: {}'.format(shape_preset))
    LOGGER.debug('shape_direction: {}'.format(shape_direction))
    LOGGER.debug('ref_transform: {}'.format(ref_transform))
    LOGGER.debug('matrix: {}'.format(matrix))
    LOGGER.debug('scale: {}'.format(scale))
    LOGGER.debug('name: {}'.format(name))
    LOGGER.debug('-' * 80)
    ###########################################################################

    # Check inputs ############################################################
    if not transform_type and not ref_transform:
        raise RuntimeError(
            "Unable to create any shape without any specified transform_type "
            "or ref_transform.")

    if transform_type:
        if transform_type not in maya_lib.TRANSFORM_TYPES:
            valid_types = maya_lib.TRANSFORM_TYPES
            LOGGER.debug('Valid types are:')
            for valid_type in valid_types:
                LOGGER.debug('{}- {}'.format(SPACE, valid_type))
            raise TypeError(
                "specified transform_type '{}' is not valid.".format(
                    transform_type))
    if shape_type:
        if shape_type not in maya_lib.SHAPE_TYPES:
            valid_types = maya_lib.SHAPE_TYPES
            LOGGER.debug('Valid types are:')
            for valid_type in valid_types:
                LOGGER.debug('{}- {}'.format(SPACE, valid_type))
            raise TypeError(
                "specified shape_type '{}' is not valid. Valid types are: '{}"
                .format(shape_type, valid_types))
    ###########################################################################

    # Log inputs ##############################################################
    transform = ''
    # Create transform ####################################################
    if transform_type and matrix:
        transform = create_transform(
            transform_type=transform_type, name=name, parent=parent)
        length = len(matrix)
        if length != 16:
            raise ValueError(
                'matrix had invalid size {}'.format(length))
        pm.xform(transform, ws=True, matrix=matrix)
        LOGGER.debug(
            'succesfully created transform: {}'.format(transform))
    elif ref_transform:
        if type(ref_transform) in (str, unicode):
            transform = pm.PyNode(ref_transform)
        else:
            if ref_transform.type() not in ('transform', 'joint'):
                raise TypeError(
                    'ref_transform was espected to be of type transform or '
                    'joint, got {})'.format(ref_transform.type()))

    LOGGER.debug('transform: {}'.format(transform))
    #######################################################################

    # Create Shapes #######################################################
    shapes = []
    if shape_type and transform:
        LOGGER.debug(
            "{}Adding shape(s) of type '{}' to transform '{}'...".format(
                SPACE * 3, shape_type, transform))
        LOGGER.debug(
            "{}shape_preset: '{}'".format(SPACE * 4, shape_preset))
        LOGGER.debug(
            "{}shape_direction: '{}'".format(SPACE * 4, shape_direction))
        LOGGER.debug("{}scale: '{}'".format(SPACE * 4, scale))
        LOGGER.debug("{}transform: '{}'".format(SPACE * 4, transform))
        shapes.append(
            create_shape(
                shape_type,
                transform=transform,
                shape_preset=shape_preset,
                shape_direction=shape_direction,
                scale=scale,
                name=transform))
    LOGGER.debug('shapes:')
    [LOGGER.debug('{}- {}'.format(SPACE, s)) for s in shapes]
    #######################################################################

    return transform


def create_items(
        transform_type=DEFAULT_TRANSFORM_TYPE,
        shape_type=None,
        shape_preset=rig_lib.DEFAULT_CONTROLLER,
        shape_direction=DEFAULT_DIRECTION,
        ref_transforms=[],
        matrices=[list(IDENTITY), ],
        scale=DEFAULT_SCALE,
        name='new_item#'):
    """Create Items."""
    # Log inputs ##############################################################
    LOGGER.debug('-' * 80)
    LOGGER.debug('transform_type: {}'.format(transform_type))
    LOGGER.debug('shape_type: {}'.format(shape_type))
    LOGGER.debug('shape_preset: {}'.format(shape_preset))
    LOGGER.debug('shape_direction: {}'.format(shape_direction))
    LOGGER.debug('ref_transforms: {}'.format(ref_transforms))
    LOGGER.debug('matrices: {}'.format(matrices))
    LOGGER.debug('scale: {}'.format(scale))
    LOGGER.debug('name: {}'.format(name))
    LOGGER.debug('-' * 80)
    ###########################################################################

    transforms = []
    if transform_type and matrices:
        LOGGER.debug(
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
        LOGGER.debug(
            'ref transforms provided. Using ref transforms...')
        for ref_transform in ref_transforms:
            transforms.append(ref_transform)

    LOGGER.debug('transforms: {}'.format(transforms))
    return transforms


def create_preset_curve(
        shape_preset=rig_lib.DEFAULT_CONTROLLER,
        transform_type=DEFAULT_TRANSFORM_TYPE,
        shape_direction=DEFAULT_DIRECTION,
        scale=DEFAULT_SCALE,
        name='new_preset_curve#'):
    """Create a controller using create_item function."""
    # Log inputs ##############################################################
    LOGGER.debug('-' * 80)
    LOGGER.debug('shape_preset: {}'.format(shape_preset))
    LOGGER.debug('transform_type: {}'.format(transform_type))
    LOGGER.debug('shape_direction: {}'.format(shape_direction))
    LOGGER.debug('scale: {}'.format(scale))
    LOGGER.debug('name: {}'.format(name))
    LOGGER.debug('-' * 80)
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


def create_controller(
        name='new_controller#',
        shape_preset=rig_lib.DEFAULT_CONTROLLER,
        shape_direction=DEFAULT_DIRECTION,
        side=None,
        scale=DEFAULT_SCALE,
        parent=None,
        naming_convention=DEFAULT_NAMING_CONVENTION
):
    return create_item(
        shape_type='nurbsCurve',
        shape_preset=shape_preset,
        shape_direction=shape_direction,
        scale=scale,
        parent=parent,
        name=naming_convention.get_name(
            core_name=name, item_type='controller', side=side))
