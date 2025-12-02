# Maya
from maya import cmds

# Pymel
from pymel import core as pm

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER

# Local Relative Imports
from .constants import DEFORMABLE_TYPES


def display_shape(item: str, state=False) -> bool:
    """

    Args:
        item: item name
        state: visibility state of the shape you want to apply.

    Returns:
        True if done

    Raises:
        ValueError: if provided item is empty
    """
    if not item:
        raise ValueError(f'Expected an item, got: {item}.')
    shapes = cmds.listRelatives(item, shapes=True)
    for shape in shapes:
        cmds.setAttr(f'{shape}.visibility', state)
    return True


def display_shapes(items, state=False):
    if not items:
        raise ValueError('Expected a list with at least one item, got: '
                         f'{items}.')
    for item in items:
        display_shape(item=item, state=state)
    return True


def delete_items_shapes(items):
    for item in items:
        delete_item_shapes(item)


def delete_item_shapes(item):
    if isinstance(item, (list, tuple)):
        raise TypeError(f'Expected a single item, got {type(item)}')
    shapes = item.getShapes()
    LOGGER.info(f'Deleting {len(shapes)} shapes...')
    pm.delete(shapes)


def get_shape_scale(size, ref_size, scale):
    ratio = float(size) / float(ref_size)
    scale = [s * ratio for s in scale]
    return scale

def get_deformable_items() -> list[str]:
    """Get a list of transforms that have a deformable shape."""
    deformable_items = []
    items = cmds.ls(type=DEFORMABLE_TYPES, long=True) or []
    for item in items:
        transforms = cmds.listRelatives(item, parent=True, fullPath=True) or []
        if len(transforms) != 1:
            raise IndexError('Unexpected amount of transforms')
        transform = transforms[0]
        if transform not in deformable_items:
            deformable_items.append(transform)
    return deformable_items


def is_intermediate(shape: str) -> bool:
    return cmds.getAttr(f"{shape}.intermediateObject")


def get_ghost_shapes(item: str) -> list[str]:
    """Get Ghost Shapes."""
    assert not isinstance(item, (list, tuple))
    shapes = cmds.listRelatives(item, c=True, s=True, fullPath=True)
    if cmds.objectType(item) in DEFORMABLE_TYPES:
        shapes = [item]

    ghost_shapes = []
    for shape in shapes:
        connections = cmds.listConnections(shape)
        intermediate = is_intermediate(shape)
        if connections:
            real_connections = []
            for connection in connections:
                if cmds.objectType(connection) != 'hyperLayout':
                    real_connections.append(connection)
            if not real_connections:
                if intermediate:
                    ghost_shapes.append(shape)
        else:
            if intermediate:
                ghost_shapes.append(shape)
    return ghost_shapes


def get_items_ghost_shapes(items: list=None):
    """Get Items Ghost Shapes."""
    items_ghost_shapes = []
    if not items:
        items = get_deformable_items()
        if not items:
            raise RuntimeError('No deformable item found from the scene')
    for item in items:
        ghost_shapes = get_ghost_shapes(item)
        if ghost_shapes:
            items_ghost_shapes.extend(ghost_shapes)
    return items_ghost_shapes
