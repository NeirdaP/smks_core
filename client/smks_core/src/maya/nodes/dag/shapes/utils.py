# Maya
from maya import cmds

# Pymel
from pymel import core as pm

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER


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
