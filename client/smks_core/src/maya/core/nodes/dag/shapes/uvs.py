# Maya
from maya import cmds, mel

# Core
from smks_core.src.exceptions import NoShapeError, TooManyShapesError

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER, Indent, print_list

# Local Imports
from .enums import SampleSpaceEnum


def get_sorted_shapes_dict(item, shape_type='all') -> list:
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

    shapes = cmds.listRelatives(item, shapes=True, noIntermediate=False,
                                fullPath=True) or []
    deformed_shapes = cmds.listRelatives(item, shapes=True,
                                         noIntermediate=True,
                                         fullPath=True) or []
    deformed_set = set(deformed_shapes)

    returned_shapes = []
    for shape in shapes:
        if shape in deformed_set:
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
#         if cmds.getAttr(intermediate_attr) != state:
#             LOGGER.debug('Setting {} to state {}'.format(
#                 intermediate_attr, state))
#             cmds.setAttr(intermediate_attr, state)
#             changed_shapes.append(shape)
#     return changed_shapes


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


def transfer_shape_uvs(source_shape: str, destination_shape: str,
                       transfer_uvs: int=1,
                       sample_space: int= SampleSpaceEnum.WORLD,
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

    if cmds.objectType(source_shape) != 'mesh':
        raise TypeError(f'Expected source_shape of type Mesh, got '
                        f'{cmds.objectType(source_shape)}.')
    if cmds.objectType(destination_shape) != 'mesh':
        raise TypeError(f'Expected destination_shape of type Mesh, got '
                        f'{cmds.objectType(destination_shape)}.')

    destination_shape_intermediate_state = cmds.getAttr(
            f'{destination_shape}.intermediateObject')
    if destination_shape_intermediate_state:
        cmds.setAttr(f'{destination_shape}.intermediateObject',
                     False)

    destination_shape_lock_state = cmds.lockNode(destination_shape,
                                                 query=True)[0]
    if destination_shape_lock_state:
        LOGGER.warning(f'{ind.nt(4)}{destination_shape} is locked. '
                       f'Unlocking it...')
        cmds.lockNode(destination_shape, lock=False)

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
    cmds.transferAttributes(source_shape, destination_shape, **kwargs)

    if delete_history:
        cmds.delete(destination_shape, ch=True)

    if destination_shape_intermediate_state:
        cmds.setAttr(f'{destination_shape}.intermediateObject',
                     destination_shape_intermediate_state)

    if destination_shape_lock_state:
        cmds.lockNode(destination_shape, lock=destination_shape_lock_state)


def layout_uvs(mshs: list):
    cmds.select(mshs)
    mel.eval('LayoutUV')
