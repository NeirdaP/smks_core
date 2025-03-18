from maya import cmds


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
