from smks_core.logging import LOGGER, SPACE
import maya.cmds
from ..utils.maya import xforms
from ..utils.maya import IDENTITY
from smks_core.rigging.create import abstract
from . import DEFAULT_TRANSFORM_TYPE
from . import DEFAULT_CONTROLLER
from . import DEFAULT_AIM_AXIS


DEFAULT_MATRICES = [list(IDENTITY), ]
DEFAULT_CREATION_MODE = 1


def get_matrix_from_position(position):
    assert len(position) == 3, f'Expected a 3 dimensional vector position, ' \
                               f'got: {position} of type: {type(position)}.'
    matrix = list(IDENTITY)
    matrix[12:15] = position
    length = len(matrix)
    if length != 16:
        raise RuntimeError(f'matrix had invalid size {length}')
    return matrix


def get_ignore_selection_matrices(selected_items):
    """
    Return single matrix at the world's identity
    :param selected_items:
    :type selected_items:
    :return:
    :rtype:
    """
    return list(DEFAULT_MATRICES)


def get_create_at_center_matrices(selected_items):
    matrix = get_matrix_from_position(
        xforms.get_pivots_center(selected_items))
    return [matrix, ]


def get_create_for_each_matrices(selected_items):
    flatten_selected_items = maya.cmds.ls(selected_items, flatten=True)
    matrices = []
    LOGGER.debug('matrices:')
    for item in flatten_selected_items:
        matrix = get_matrix_from_position(
            xforms.get_item_position(item))
        LOGGER.debug('{}- {}'.format(SPACE, matrix))
        matrices.append(matrix)
    return matrices


def get_matrices_and_ref_transforms(
        transform_type=DEFAULT_TRANSFORM_TYPE,
        shape_type=DEFAULT_CONTROLLER,
        selected_items=[],
        ref_transforms=[],
        mode=DEFAULT_CREATION_MODE):
    """
    mode 1 = ignore_selection_matrices
    mode 2 = create_at_center_matrices
    mode 3 = create_for_each_matrices
    """

    callbacks = (
        get_ignore_selection_matrices,
        get_create_at_center_matrices,
        get_create_for_each_matrices,
    )

    matrices = list(DEFAULT_MATRICES)
    LOGGER.debug('selected_items: {}'.format(selected_items))
    LOGGER.debug('ref_transforms: {}'.format(ref_transforms))
    LOGGER.debug('mode: {}'.format(mode))

    if selected_items and mode:
        if mode == 1:
            ''' If ignore selection '''
            ref_transforms = []
        elif mode == 2 and not transform_type:
            ref_transforms = []
        matrices = callbacks[mode - 1](selected_items)
    # if matrices:
    #     pprint.pprint(matrices)

    if not transform_type and not shape_type:
        raise RuntimeError(
            "Please specify at least a transform or a shape type")

    if all([not transform_type, not ref_transforms]) and shape_type:
        raise RuntimeError(
            "Please specify a transform type or select transforms to create "
            "new shapes on")

    LOGGER.debug('matrices: {}'.format(matrices))
    LOGGER.debug('ref_transforms: {}'.format(ref_transforms))
    return {'matrices': matrices, 'ref_transforms': ref_transforms}


def smart_create_items(
        transform_type=DEFAULT_TRANSFORM_TYPE,
        shape_type=DEFAULT_CONTROLLER,
        shape_preset=DEFAULT_CONTROLLER,
        shape_direction=DEFAULT_AIM_AXIS,
        ref_transforms=[],
        selected_items=[],
        mode=DEFAULT_CREATION_MODE):

    LOGGER.info('-' * 80)
    LOGGER.info('transform_type: {}'.format(transform_type))
    LOGGER.info('shape_type: {}'.format(shape_type))
    LOGGER.info('shape_preset: {}'.format(shape_preset))
    LOGGER.info('shape_direction: {}'.format(shape_direction))
    LOGGER.info('ref_transforms: {}'.format(ref_transforms))
    LOGGER.info('selected_items: {}'.format(selected_items))
    LOGGER.info('mode: {}'.format(mode))

    LOGGER.info('-' * 80)

    mode_data = get_matrices_and_ref_transforms(
        transform_type=transform_type,
        shape_type=shape_type,
        ref_transforms=ref_transforms,
        selected_items=selected_items,
        mode=mode,)
    LOGGER.info('mode_data: {}'.format(mode_data))

    # Get Matrices
    matrices = mode_data.get('matrices')
    LOGGER.debug('matrices:')
    for matrix in matrices:
        LOGGER.debug('{}- {}'.format(SPACE, matrix))

    # create.create_multi(
    #     transform_type=transform_type,
    #     shape_type=shape_type,
    #     shape_preset=shape_preset,
    #     shape_direction=shape_direction,
    #     ref_transforms=mode_data.get('ref_transforms'),
    #     matrices=matrices)
    # create.create_items(
    #     transform_type=transform_type,
    #     shape_type=shape_type,
    #     shape_preset=shape_preset,
    #     shape_direction=shape_direction,
    #     ref_transforms=mode_data.get('ref_transforms'),
    #     matrices=matrices)

    if ref_transforms and matrices:
        raise ValueError(
            'Please only use ref_transforms or matrices separately')
    elif ref_transforms and not matrices:
        LOGGER.info('Returning provided ref_transforms without modification.')
        return ref_transforms
    elif transform_type and matrices:
        LOGGER.debug('Using provided matrices to transform new items...')
        transforms = []
        for matrix in matrices:
            transforms.append(
                abstract.dag_node(
                    # ref_transform='',
                    shape_type=shape_type,
                    matrix=matrix,
                    shape_direction=shape_direction,
                    shape_preset=shape_preset,
                    transform_type=transform_type
                )
            )
        LOGGER.debug('transforms: {}'.format(transforms))
        return transforms
    else:
        raise ValueError('Unrecognized configuration.')
