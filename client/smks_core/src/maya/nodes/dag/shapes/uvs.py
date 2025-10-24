import sys
from typing import List, Union

import pymel.core as pm

from smks_core.src.exceptions import (NoComponentsShapeError, NoShapeError,
                                      TooManyShapesError)
from smks_core.src.smks_utils.logging import print_list
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.logging.indent import Indent
from smks_core.src.maya.nodes.dag.shapes.get.pymel import (
    get_shape_atomic_components)
from smks_core.src.maya.nodes.xforms.constants import PM_TRANSFORM_TYPES
from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.smks_utils.python.object_types import check_type


class SampleSpaceEnum:
    WORLD = 0
    LOCAL = 1
    UV = 3
    COMPONENT = 4
    TOPOLOGY = 5


SAMPLE_SPACE_LABELS = ('world',
                       'local',
                       '_DEPRECATED_',
                       'uv',
                       'component',
                       'topology')


TRANSFER_UVS_LABELS = ('None', 'Single', 'All')


def get_sorted_shapes_dict(item, shape_type='all') -> List:
    """
    Args:
        item:
        shape_type:

    Returns:
        dict of item's shapes sorted by shape type (orig, deformed)
    """
    valid_shape_types = ('all', 'orig', 'deformed')
    if shape_type not in valid_shape_types:
        raise RuntimeError(
            "shape_type must be one the following valid_types: {}".format(
                valid_shape_types))
    shapes = pm.listRelatives(
        item, shapes=True, noIntermediate=False, fullPath=True)
    deformed_shapes = pm.listRelatives(
        item, shapes=True, noIntermediate=True, fullPath=True)
    returned_shapes = []
    for shape in shapes:
        if shape in deformed_shapes:
            if shape_type in ('deformed', 'all'):
                returned_shapes.append(shape)
        else:
            if shape_type in ('orig', 'all'):
                returned_shapes.append(shape)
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
    :param source_msh: Deformable item's transform node.
    :type source_msh: pm.nt.Transform
    :return: dict of source_msh's shapes sorted by type (orig or deformed).
    :rtype: dict
    """

    if not isinstance(source_msh, PM_TRANSFORM_TYPES):
        raise TypeError(f'Expected a source_msh of type {PM_TRANSFORM_TYPES}, '
                        f'got {type(source_msh)}.')

    source_shapes = {}
    for shape_type in ('orig', 'deformed'):
        shapes = get_sorted_shapes_dict(source_msh, shape_type=shape_type)
        print_list(shapes, 'source_{}_shapes'.format(shape_type), 2)
        source_shapes[shape_type] = shapes
    return source_shapes


def get_destination_shapes_dict(dest_msh):
    """
    Return a single destination shape to transfer UVs to and return an error
    if more than one shape candidate is found.
    """
    dest_shapes = {}
    for shape_type in ('orig', 'deformed'):
        shapes = get_sorted_shapes_dict(dest_msh, shape_type=shape_type)
        print_list(shapes, 'dest_{}_shapes'.format(shape_type), 2)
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
    if not get_shape_atomic_components(shape):
        raise NoComponentsShapeError(f"shape '{shape}' has no "
                                                f"components.")


def check_destination_shapes(dest_msh):
    dest_shapes = get_destination_shapes_dict(dest_msh)
    dest_shape_orig = dest_shapes.get('orig', [])
    if not dest_shape_orig and not dest_shapes.get('deformed', []):
        raise NoShapeError(
            'No destination shape found from item {}.'.format(dest_msh))
    if len(dest_shape_orig) > 1:
        raise TooManyShapesError(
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
        raise NoShapeError(f'No source shape found from item '
                                      f'{source_msh}.')
    source_orig_shapes = source_shapes.get('orig', [])
    if len(source_orig_shapes) > 1:
        raise TooManyShapesError(f'More than one source shape found '
                                            f'for {source_msh}',
                                                      shapes=source_orig_shapes)
    for shape_type in ('orig', 'deformed'):
        shapes = source_shapes.get(shape_type, [])
        LOGGER.info(f'shapes: {shapes}')
        for shape in shapes:
            check_shape_has_components(shape)


def get_valid_source_shape(source_msh, indent=0):
    """

    :param source_msh:
    :type source_msh: pm.nt.Transform
    :param indent:
    :type indent: int
    :return:
    :rtype:
    :raises:
        TooManyShapesError:
    """
    # get_source_shapes_dict(source_msh)
    ind = Indent(indent)
    source_shapes = get_source_shapes_dict(source_msh)
    LOGGER.info(f'source_shapes: {source_shapes}')
    if sys.version.startswith('2'):
        for key, value in source_shapes.items():
            LOGGER.info(f'{ind.nt(1)}{key}: {value}')
    elif sys.version.startswith('3'):
        for key, value in source_shapes.items():
            LOGGER.info(f'{ind.nt(1)}{key}: {value}')
    shapes_deformed = source_shapes.get('deformed')
    if not shapes_deformed:
        raise RuntimeError(f'No shape_deformed could be found from '
                           f'{source_msh}')
    if len(shapes_deformed) > 1:
        raise TooManyShapesError(
            f'More than one Deformed Shape was found from {source_msh}',
            shapes=shapes_deformed)
    valid_source_shape = shapes_deformed[0]

    LOGGER.info('Returning valid_source_shape: {} ({})'.format(
        valid_source_shape, type(valid_source_shape)))
    if not valid_source_shape:
        raise RuntimeError('No valid_source_shape could be found.')
    return valid_source_shape


def get_valid_dest_shape(dest_msh):
    """Check if input meshes are valid for UV transfer."""
    dest_shapes = get_destination_shapes_dict(dest_msh)
    valid_dest_shapes = []
    for shape_type in ('orig', 'deformed'):
        shapes = dest_shapes.get(shape_type, [])
        if shape_type == 'orig' and shapes:
            if len(shapes) > 1:
                raise TooManyShapesError(
                    'More than one destination shape found for {}'.format(
                        dest_msh), shapes=shapes)
            valid_dest_shapes = shapes
        elif shape_type == 'deformed' and not valid_dest_shapes:
            if len(shapes) > 1:
                raise TooManyShapesError(
                    'More than one destination shape found for {}'.format(
                        dest_msh), shapes=shapes)
            valid_dest_shapes = shapes
    print_list(valid_dest_shapes, 'valid_dest_shapes', 1)
    if not valid_dest_shapes:
        raise NoShapeError(
            'No suitable dest_shape could be found from item {}'.format(
                dest_msh))
    valid_dest_shape = valid_dest_shapes[0]
    return valid_dest_shape


def get_intermediate_states(shapes):
    return {shape: shape.intermediateObject.get() for shape in shapes}


def set_intermediate_state(shape, state):
    intermediate_attr = shape.intermediateObject
    if intermediate_attr.get() != state:
        LOGGER.info(f'Setting {intermediate_attr} state to: {state}')
        intermediate_attr.set(state)


def transfer_shape_uvs(
        source_transform: Union[pm.nt.Transform, pm.nt.Joint],
        destination_transform: Union[pm.nt.Transform, pm.nt.Joint],
        transfer_uvs: int=1,
        sample_space: int=SampleSpaceEnum.WORLD,
        delete_history: bool=True,
        relock: bool=False):
    """
    transfer Uvs from a specific source shape to a destination shape.
    Args:
        source_transform:
        destination_transform:
        transfer_uvs:
        sample_space:
        delete_history:
        relock:

    Returns:
    """
    if not isinstance(source_transform, PM_TRANSFORM_TYPES):
        raise TypeError(f'Expected a {PM_TRANSFORM_TYPES} node, got '
                        f'{type(source_transform)}.')
    if not isinstance(destination_transform, PM_TRANSFORM_TYPES):
        raise TypeError(f'Expected a {PM_TRANSFORM_TYPES} node, got '
                        f'{type(destination_transform)}.')

    shape_type = MayaShapeType.MESH.value
    check_type(shape_type, str, 'shape_type')
    source_shapes = source_transform.getShapes(type=shape_type)
    dest_shapes = destination_transform.getShapes(type=shape_type)

    for source_shape in source_shapes:
        if not isinstance(source_shape, pm.nt.Mesh):
            raise TypeError(f'Expected a source_shape of type mesh shape, got: '
                            f'{source_shape} ({type(source_shape)})".')

    for dest_shape in dest_shapes:
        if not isinstance(dest_shape, pm.nt.Mesh):
            raise TypeError(f'Expected a dest_shape of type mesh shape, got: '
                            f'{dest_shape} ({type(dest_shape)})".')

    if len(source_shapes) > 1:
        raise IndexError(f'Expected only 1 source shape, got '
                         f'{len(source_shapes)}')

    # set shape states
    shape_states = get_intermediate_states(dest_shapes)
    for shape, state in shape_states.items():
        state = (shape.name() != dest_shape.name())
        set_intermediate_state(shape, state)

    # transfer uvs
    # mc.select(source_item, dest_item, replace=True)


def transfer_shape_uvs(source_shape: pm.nt.Mesh, destination_shape: pm.nt.Mesh,
                       transfer_uvs: int=1,
                       sample_space: int=SampleSpaceEnum.WORLD,
                       delete_history: bool=True,
                       default_uv_channel: str='UVChannel_1',
                       relock: bool=False):
    """
    Transfer UVs from a source mesh shape to a destination mesh shape.
    Args:
        source_shape: source shape that hold the desired UV coordinates.
        destination_shape: destination shape with wrong UV coordinates.
        transfer_uvs: transfer uvs parameter
        sample_space: sample space parameter
        delete_history: set to True if you want to delete the
        transferAttribute node after transferring (recommended).
        default_uv_channel: default uv channel name
        relock: set True if the destination_shape need to be re-locked after
        transferring.

    Raises:
        TypeError: if source_shape or destination_shape is not of type Mesh.
    """
    ind = Indent(0)

    if not isinstance(source_shape, pm.nt.Mesh):
        raise TypeError(f'Expected source_shape of type Mesh, got '
                        f'{type(source_shape)}.')
    if not isinstance(destination_shape, pm.nt.Mesh):
        raise TypeError(f'Expected destination_shape of type Mesh, got '
                        f'{type(destination_shape)}.')

    destination_shape_intermediate_state = \
        destination_shape.intermediateObject.get()
    if destination_shape_intermediate_state:
        destination_shape.intermediateObject.set(False)

    destination_shape_lock_state = pm.lockNode(destination_shape, query=True)[0]
    if destination_shape_lock_state:
        LOGGER.warning(f'{ind.nt(4)}{destination_shape} is locked. '
                       f'Unlocking it...')
        pm.lockNode(destination_shape, lock=False)

    kwargs = {'transferPositions': 0,
              'transferNormals': 0,
              'transferUVs': transfer_uvs,
              'transferColors': 2,
              'sampleSpace': sample_space,
              'sourceUvSpace': default_uv_channel,
              'targetUvSpace': default_uv_channel,
              'searchMethod': 3,
              'flipUVs': 0,
              'colorBorders': 1}
    transfer_node = pm.transferAttributes(source_shape, destination_shape,
                                          **kwargs)
    if delete_history:
        pm.delete(destination_shape, ch=True)

    # re-set shape states back to normal
    if destination_shape_intermediate_state:
        destination_shape.intermediateObject.set(
            destination_shape_intermediate_state)

    # re-lock
    if destination_shape_lock_state:
        pm.lockNode(destination_shape, lock=destination_shape_lock_state)


def transfer_uv(
        source_transform, dest_transforms, transfer_uvs=1,
        sample_space=SampleSpaceEnum.WORLD, delete_history=True, relock=False):
    """
    Transfer UVs from source_msh to dest_meshes list.
    transferUVs: Controls UV set transfer.
        0 means no UV sets are transferred,
        1 means that a single UV set (specified by sourceUVSet and targetUVSet)
            is transferred
        2 means that all UV sets are transferred.

    sampleSpace: Selects which space the attribute transfer is performed in.
        0 is world space,
        1 is models space,
        4 is component-based,
        5 is topology-based.

        The default is world space.
    Args:
        source_transform: source shape holding desired UVs (shape)
        dest_transforms: destination shapes to update UVs for (shape)
        transfer_uvs:
        sample_space:
        delete_history:
        relock:

    Returns:

    """
    if not isinstance(source_transform, PM_TRANSFORM_TYPES):
        raise TypeError(f'Expected a transform or joint node, got '
                        f'{type(source_transform)}.')

    if not dest_transforms:
        raise ValueError(f'Expected dest_shapes input, got: {dest_transforms} '
                         f'({type(dest_transforms)})')
    if type(dest_transforms) not in (list, tuple):
        raise ValueError(f'Expected {(list, tuple)} input for dest_shapes, got '
                         f'{type(dest_transforms)}')

    if sample_space not in (0, 4):
        raise RuntimeError(f'sample_space should be either 0 (World) or 4 '
                           f'(Component) (Given Value: {sample_space})')

    for dest_shape in dest_transforms:
        transfer_shape_uvs(source_transform, dest_shape,
                           transfer_uvs=transfer_uvs, sample_space=sample_space,
                           delete_history=delete_history, relock=relock)


def layout_uvs(mshs: List[pm.nt.Transform]):
    pm.select(mshs)
    pm.runtime.LayoutUV()
