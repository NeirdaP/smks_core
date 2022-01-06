import sys
import pymel.core as pm
from smks_core.logging import LOGGER, SPACE, Indent
from smks_core.utils.python import list_tools
from smks_core.utils.maya import pymel_tools
from . import shapes as maya_shapes
from . import exceptions


def get_sorted_shapes_dict(item, shape_type='all'):
    """
    :return: dict of item's shapes sorted by shape type (orig, deformed)
    :rtype: dict
    """
    LOGGER.info('Getting shapes of type {} from item \'{}\'...'.format(
        shape_type, item))
    valid_shape_types = ('all', 'orig', 'deformed')
    if shape_type not in valid_shape_types:
        raise RuntimeError(
            "shape_type must be one the following valid_types: {}".format(
                valid_shape_types))
    shapes = pm.listRelatives(
        item, shapes=True, noIntermediate=False, fullPath=True)
    deformed_shapes = pm.listRelatives(
        item, shapes=True, noIntermediate=True, fullPath=True)
    LOGGER.info('{}shapes: {}'.format(SPACE, shapes))
    LOGGER.info('{}deformed_shapes: {}'.format(SPACE, deformed_shapes))
    returned_shapes = []
    for shape in shapes:
        LOGGER.debug('{}- {}'.format(SPACE, shape))
        if shape in deformed_shapes:
            if shape_type in ('deformed', 'all'):
                returned_shapes.append(shape)
        else:
            if shape_type in ('orig', 'all'):
                returned_shapes.append(shape)
    LOGGER.info('Returning: {}'.format(returned_shapes))
    return returned_shapes


# def set_intermediate(shapes, state=True):
#     changed_shapes = []
#     if not shapes:
#         raise RuntimeError('No shapes provided')
#     LOGGER.debug('Setting {} shapes...'.format(len(shapes)))
#     for shape in shapes:
#         intermediate_attr = '{}.intermediateObject'.format(shape)
#         if mc.getAttr(intermediate_attr) != state:
#             LOGGER.debug('Setting {} to state {}'.format(
#                 intermediate_attr, state))
#             mc.setAttr(intermediate_attr, state)
#             changed_shapes.append(shape)
#     return changed_shapes


def get_source_shapes_dict(source_msh):
    """
    Return a single destination shape to transfer UVs to and return an error
    if more than one shape candidate is found.
    """
    LOGGER.debug('{}source_msh: {}'.format(SPACE, source_msh))

    source_shapes = {}
    for shape_type in ('orig', 'deformed'):
        shapes = get_sorted_shapes_dict(source_msh, shape_type=shape_type)
        list_tools.print_list(shapes, 'source_{}_shapes'.format(shape_type), 2)
        source_shapes[shape_type] = shapes
        if shape_type == 'orig' and shapes:
            LOGGER.debug(
                '{}using {} shapes as source shapes...'.format(
                    SPACE * 2, shape_type))
    return source_shapes


def get_destination_shapes_dict(dest_msh):
    """
    Return a single destination shape to transfer UVs to and return an error
    if more than one shape candidate is found.
    """
    LOGGER.debug('{}dest_msh: {}'.format(SPACE, dest_msh))
    dest_shapes = {}
    for shape_type in ('orig', 'deformed'):
        shapes = get_sorted_shapes_dict(dest_msh, shape_type=shape_type)
        list_tools.print_list(shapes, 'dest_{}_shapes'.format(shape_type), 2)
        if shapes:
            dest_shapes[shape_type] = shapes
    return dest_shapes


# def get_destination_shape(dest_msh):
#     dest_shapes = get_destination_shapes_dict(dest_msh)
#     if not dest_shapes:
#         raise exceptions.NoShapeError(
#             'No destination shape could be found from {}.'.format(dest_msh))
#     if len(dest_shapes) > 1:
#         raise exceptions.TooManyShapesError(
#             'More than one ({}) destination shape has been found from {}.'
#             .format(len(dest_shapes), dest_msh))
#     return dest_shapes[0]


def check_shape_has_components(shape):
    """Check if given shape has components to detect empty shapes."""
    LOGGER.debug("Checking if shape '{}' is deformable...".format(shape))
    if not maya_shapes.get_shape_atomic_components(shape):
        LOGGER.debug("{}Is not deformable!".format(SPACE))
        raise exceptions.NoComponentsShapeError(
            "shape '{}' has no components.".format(shape))
    LOGGER.debug("{}Is deformable.".format(SPACE))


def check_destination_shapes(dest_msh):
    dest_shapes = get_destination_shapes_dict(dest_msh)
    dest_shape_orig = dest_shapes.get('orig', [])
    if not dest_shape_orig and not dest_shapes.get('deformed', []):
        raise exceptions.NoShapeError(
            'No destination shape found from item {}.'.format(dest_msh))
    if len(dest_shape_orig) > 1:
        raise exceptions.TooManyShapesError(
            'More than one destination shape found for {}'.format(dest_msh),
            shapes=dest_shape_orig)
    for shape_type in ('orig', 'deformed'):
        shapes = dest_shapes.get(shape_type, [])
        for shape in shapes:
            check_shape_has_components(shape)


def check_source_shapes(source_msh):
    source_shapes = get_source_shapes_dict(source_msh)
    if not source_shapes.get('orig', []) and not source_shapes.get(
            'deformed', []):
        raise exceptions.NoShapeError(
            'No source shape found from item {}.'.format(source_msh))
    source_orig_shapes = source_shapes.get('orig', [])
    if len(source_orig_shapes) > 1:
        raise exceptions.TooManyShapesError(
            'More than one source shape found for {}'.format(source_msh),
            shapes=source_orig_shapes)
    for shape_type in ('orig', 'deformed'):
        shapes = source_shapes.get(shape_type, [])
        LOGGER.info('shapes: {}'.format(shapes))
        for shape in shapes:
            check_shape_has_components(shape)


def get_valid_source_shape(source_msh, indent=0):
    # get_source_shapes_dict(source_msh)
    ind = Indent(indent)
    source_shapes = get_source_shapes_dict(source_msh)
    LOGGER.info('source_shapes: {}'.format(source_shapes))
    if sys.version.startswith('2'):
        for key, value in source_shapes.iteritems():
            LOGGER.info('{}{}: {}'.format(ind.nt(1), key, value))
    elif sys.version.startswith('3'):
        for key, value in source_shapes.iteritems():
            LOGGER.info('{}{}: {}'.format(ind.nt(1), key, value))
    shapes_deformed = source_shapes.get('deformed')
    if not shapes_deformed:
        raise RuntimeError('No shape_deformed could be found from {}'.format(
            source_msh))
    if len(shapes_deformed) > 1:
        raise RuntimeError(
            'More than one Deformed Shape was found from {}'.format(
                source_msh))
    valid_source_shape = shapes_deformed[0]

    LOGGER.info('Returning valid_source_shape: {} ({})'.format(
        valid_source_shape, type(valid_source_shape)))
    if not valid_source_shape:
        raise RuntimeError('No valid_source_shape could be found.')
    return valid_source_shape


def get_valid_dest_shape(dest_msh):
    """Check if input meshes are valid for UV transfer."""
    LOGGER.debug('dest_msh: {}'.format(dest_msh))
    dest_shapes = get_destination_shapes_dict(dest_msh)
    valid_dest_shapes = []
    for shape_type in ('orig', 'deformed'):
        shapes = dest_shapes.get(shape_type, [])
        if shape_type == 'orig' and shapes:
            if len(shapes) > 1:
                raise exceptions.TooManyShapesError(
                    'More than one destination shape found for {}'.format(
                        dest_msh), shapes=shapes)
            LOGGER.debug(
                '{}using {} shapes as valid_dest_shapes...'.format(
                    SPACE * 2, shape_type))
            valid_dest_shapes = shapes
        elif shape_type == 'deformed' and not valid_dest_shapes:
            if len(shapes) > 1:
                raise exceptions.TooManyShapesError(
                    'More than one destination shape found for {}'.format(
                        dest_msh), shapes=shapes)
            LOGGER.debug(
                '{}using {} shapes as valid_dest_shapes...'.format(
                    SPACE * 2, shape_type))
            valid_dest_shapes = shapes
    list_tools.print_list(valid_dest_shapes, 'valid_dest_shapes', 1)
    if not valid_dest_shapes:
        raise exceptions.NoShapeError(
            'No suitable dest_shape could be found from item {}'.format(
                dest_msh))
    valid_dest_shape = valid_dest_shapes[0]
    LOGGER.debug('valid_dest_shape: {}'.format(valid_dest_shape))
    return valid_dest_shape


def get_intermediate_states(item):
    shape_states = {}
    # shapes = get_sorted_shapes_dict(item)
    for shape in item.getShapes():
        # shape_short = shape.split('|')[-1]
        # intermediate_attr = '{}.intermediateObject'.format(shape)
        # shape_states[shape_short] = mc.getAttr(intermediate_attr)
        shape_states[shape] = shape.intermediateObject.get()
    return shape_states


def set_intermediate_state(shape, state):
    # _shape = pm.PyNode(shape)
    # intermediate_attr = '{}.intermediateObject'.format(shape)
    intermediate_attr = shape.intermediateObject
    if intermediate_attr.get() != state:
        LOGGER.info('Setting {} state to: {}'.format(
            intermediate_attr, state))
        intermediate_attr.set(state)
        # mc.setAttr(intermediate_attr, state)


def transfert_shape_uvs(
        source_shape,
        dest_shape,
        transferUVs=1,
        sample_space=0,
        delete_history=True,
        relock=False):
    """transfert Uvs from a specific source shape to a destination shape."""
    default_uv_channel = 'UVChannel_1'

    if not source_shape:
        raise exceptions.NoShapeError(
            'Expected a source_shape, got: "{} ({})"'.format(
                source_shape, type(source_shape)))

    if not dest_shape:
        raise exceptions.NoShapeError(
            'Expected a dest_shape, got: "{} ({})"'.format(
                dest_shape, type(dest_shape)))

    LOGGER.info('Getting source_shape from {} ({})'.format(
        source_shape, type(source_shape)))
    source_shape = pymel_tools.get_pymel_item(source_shape)
    LOGGER.info('source_shape {}'.format(source_shape))

    LOGGER.info('Getting dest_shape from {} ({})'.format(
        dest_shape, type(dest_shape)))
    dest_shape = pymel_tools.get_pymel_item(dest_shape)
    LOGGER.info('dest_shape {}'.format(dest_shape))

    # set shape states
    LOGGER.info('Getting relatives from source_shape: {} ({})...'.format(
        source_shape, type(source_shape)))
    source_item = pm.listRelatives(source_shape, p=True, fullPath=True)[0]
    dest_item = pm.listRelatives(dest_shape, p=True, fullPath=True)[0]
    shape_states = get_intermediate_states(dest_item)
    for shape, state in shape_states.iteritems():
        # shape = pm.PyNode(shape)
        LOGGER.info('{}shape {}'.format(SPACE, shape))
        # shape_full = '|'.join([dest_item.name(), shape])
        # LOGGER.debug('{}shape_full {}'.format(SPACE * 2, shape_full))
        # LOGGER.debug('{}dest_shape {}'.format(SPACE * 2, dest_shape))
        state = (shape.name() != dest_shape.name())
        LOGGER.debug('{}state: {}'.format(SPACE * 2, state))
        LOGGER.debug('{}Setting {} state to {}'.format(
            SPACE * 3, shape, state))
        set_intermediate_state(shape, state)

    # transfert uvs

    LOGGER.debug('{}Transferring attributes from {} to {}...'.format(
        SPACE * 2, source_shape, dest_shape))
    lock_state = pm.lockNode(dest_shape, query=True)[0]
    LOGGER.debug('{}lock_state: {}'.format(SPACE * 3, lock_state))
    if lock_state:
        LOGGER.warning('{}{} is locked.'.format(SPACE * 4, dest_shape))
        LOGGER.warning('{}Unlocking {}...'.format(SPACE * 5, dest_shape))
        pm.lockNode(dest_shape, lock=False)
    LOGGER.debug('source_item: {}'.format(source_item))
    LOGGER.debug('dest_item: {}'.format(dest_item))
    # mc.select(source_item, dest_item, replace=True)
    transfert_node = pm.transferAttributes(
        source_item,
        dest_item,
        transferPositions=0,
        transferNormals=0,
        transferUVs=transferUVs,
        transferColors=2,
        sampleSpace=sample_space,
        sourceUvSpace=default_uv_channel,
        targetUvSpace=default_uv_channel,
        searchMethod=3,
        flipUVs=0,
        colorBorders=1)
    LOGGER.info('{}created transfert_node: {}'.format(
        SPACE * 6, transfert_node))
    if delete_history:
        pm.delete(dest_item, ch=True)

    # re-set shape states back to normal
    for shape, state in shape_states.iteritems():
        set_intermediate_state(shape, state)

    # re-lock
    if lock_state:
        pm.lockNode(dest_shape, lock=True)


def transferUV(
        source_shape, dest_shapes, transferUVs=1,
        sample_space=0, delete_history=True, relock=False):
    """
    Transfert UVs from source_msh to dest_meshes list.

    transferUVs: Controls UV set transfer.
        0 means no UV sets are transferred,
        1 means that a single UV set (specified by sourceUVSet and targetUVSet)
            is transferred
        2 means that all UV sets are transferred.

    sampleSpace: Selects which space the attribute transfer is performed in.
        0 is world space,
        1 is model space,
        4 is component-based,
        5 is topology-based.

        The default is world space.
    :param source_shape: source shape holding desired UVs (shape)
    :param dest_shape: destination shapes to update UVs for (shape)
    """
    if not source_shape:
        raise ValueError('Expected source_shape input, got: {} ({})'.format(
            source_shape, type(source_shape)))

    if not dest_shapes:
        raise ValueError('Expected dest_shapes input, got: {} ({})'.format(
            dest_shapes, type(dest_shapes)))
    if type(dest_shapes) not in (list, tuple):
        raise ValueError('Expected list input for dest_shapes, got {}'.format(
            type(dest_shapes)))

    if sample_space not in (0, 4):
        raise RuntimeError(
            'sample_space should be either 0 (World) or 4 (Component) '
            '(Given Value: {})'.format(sample_space))

    LOGGER.info('source_shape: {}'.format(source_shape))

    LOGGER.info('dest_shapes:')
    for dest_shape in dest_shapes:
        LOGGER.info('{}dest_shape: {}'.format(SPACE, dest_shape))

        transfert_shape_uvs(
            source_shape=source_shape,
            dest_shape=dest_shape,
            transferUVs=transferUVs,
            sample_space=sample_space,
            delete_history=delete_history,
            relock=relock)


def layout_uvs(mshs=[]):
    pm.select(mshs)
    LOGGER.info('Applying Layout UV function...')
    pm.runtime.LayoutUV()
    LOGGER.info('Layout UV applyied.')
