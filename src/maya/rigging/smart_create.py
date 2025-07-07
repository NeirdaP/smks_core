from enum import Enum

from maya import cmds

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.create import dag_node
from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import \
    ShapePreset
from smks_core.src.maya.nodes.xforms.cmds import get_item_position
from smks_core.src.maya.nodes.xforms.constants import MAYA_IDENTITY
from smks_core.src.maya.nodes.xforms.enums import MayaXform
from smks_core.src.maya.nodes.xforms.pymel import get_pivots_center
from smks_core.src.maya.rigging.constants import (DEFAULT_TRANSFORM_TYPE,
                                                  DEFAULT_CONTROLLER,
                                                  DEFAULT_AIM_AXIS)
from smks_core.src.python.maths.vectors.data_formats import Vector3

DEFAULT_MATRICES = [list(MAYA_IDENTITY), ]


def get_matrix_from_position(position, base_matrix=tuple(MAYA_IDENTITY)):
    if not len(position) == 3:
        raise ValueError(f'Expected a 3 dimensional vector position, got: '
                         f'{position} of type: {type(position)}.')
    matrix = list(base_matrix)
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
    matrix = get_matrix_from_position(get_pivots_center(selected_items))
    return [matrix, ]


def get_create_for_each_matrices(selected_items):
    flatten_selected_items = cmds.ls(selected_items, flatten=True)
    matrices = []
    for item in flatten_selected_items:
        matrix = get_matrix_from_position(get_item_position(item))
        matrices.append(matrix)
    return matrices


class Mode(Enum):
    IGNORE_SELECTION_MATRICES = 0
    CREATE_AT_CENTER_MATRICES = 1
    CREATE_FOR_EACH_MATRICES = 2


MODE_TO_MATRICES_FUNCTION = {
    Mode.IGNORE_SELECTION_MATRICES: get_ignore_selection_matrices,
    Mode.CREATE_AT_CENTER_MATRICES: get_create_at_center_matrices,
    Mode.CREATE_FOR_EACH_MATRICES: get_create_for_each_matrices,
    Mode.IGNORE_SELECTION_MATRICES.value: get_ignore_selection_matrices,
    Mode.CREATE_AT_CENTER_MATRICES.value: get_create_at_center_matrices,
    Mode.CREATE_FOR_EACH_MATRICES.value : get_create_for_each_matrices}


def get_matrices_from_mode(mode, selected_items):
    if mode in MODE_TO_MATRICES_FUNCTION:
        return MODE_TO_MATRICES_FUNCTION[mode](selected_items)
    else:
        raise RuntimeError(f"Unrecognized mode: {mode}")


def get_matrices_and_ref_transforms(transform_type=DEFAULT_TRANSFORM_TYPE,
                                    shape_type=DEFAULT_CONTROLLER,
                                    selected_items: list = None,
                                    ref_transforms: list = None,
                                    mode=Mode.IGNORE_SELECTION_MATRICES):
    """
    Args:
        transform_type:
        shape_type:
        selected_items:
        ref_transforms:
        mode:

    Returns:

    """
    matrices = list(DEFAULT_MATRICES)

    if selected_items and mode:
        if mode is Mode.IGNORE_SELECTION_MATRICES:
            ref_transforms = []
        elif mode is Mode.CREATE_AT_CENTER_MATRICES and not transform_type:
            ref_transforms = []
        matrices = get_matrices_from_mode(mode, selected_items)

    if not transform_type and not shape_type:
        raise RuntimeError("Please specify at least a transform or a shape "
                           "type")

    if all([not transform_type, not ref_transforms]) and shape_type:
        raise RuntimeError("Please specify a transform type or select "
                           "transforms to create new shapes on")
    return {'matrices': matrices, 'ref_transforms': ref_transforms}


def smart_create_items(transform_type: MayaXform=DEFAULT_TRANSFORM_TYPE,
                       shape_type: MayaShapeType=DEFAULT_CONTROLLER,
                       shape_preset: ShapePreset=DEFAULT_CONTROLLER,
                       shape_direction: Vector3=DEFAULT_AIM_AXIS,
                       ref_transforms: list = None,
                       selected_items: list = None,
                       mode=Mode.IGNORE_SELECTION_MATRICES):

    LOGGER.info(f'mode: {mode}')
    LOGGER.info(f'ref_transforms: {ref_transforms}')

    mode_data = get_matrices_and_ref_transforms(transform_type=transform_type,
                                                shape_type=shape_type,
                                                ref_transforms=ref_transforms,
                                                selected_items=selected_items,
                                                mode=mode)
    LOGGER.info(f'mode_data: {mode_data}')


    # Get Matrices
    matrices = mode_data.get('matrices')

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
        raise ValueError('Please only use ref_transforms or matrices '
                         'separately')
    elif ref_transforms and not matrices:
        return ref_transforms
    elif transform_type and matrices:
        transforms = []
        for matrix in matrices:
            transforms.append(dag_node(shape_type=shape_type,
                                       matrix=matrix,
                                       shape_direction=shape_direction,
                                       shape_preset=shape_preset,
                                       transform_type=transform_type))
        return transforms
    else:
        raise ValueError('Unrecognized configuration.')
