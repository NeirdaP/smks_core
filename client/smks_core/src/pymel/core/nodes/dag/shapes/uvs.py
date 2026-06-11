import pymel.core as pm
from pymel.core.nodetypes import Transform

# Core
from smks_core.src.smks_utils.logging import LOGGER, Indent

# Core - Maya
from smks_core.src.maya.core.nodes.dag.shapes.enums import SampleSpaceEnum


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

    destination_shape_lock_state = pm.lockNode(destination_shape,
                                               query=True)[0]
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


def layout_uvs(mshs: list[Transform]):
    pm.select(mshs)
    pm.runtime.LayoutUV()
