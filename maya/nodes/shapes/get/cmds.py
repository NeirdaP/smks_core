from typing import List

from maya import cmds

from smks_core.maya.nodes.shapes.enums import MayaShape
from smks_core.python.lists import print_list


def get_shape_color(shape) -> int:
    return cmds.getAttr(f'{shape}.overrideColor')


def get_deformables_from_items(items: List[str]) -> List[str]:
    print_list(items, 'items')
    items_flat = cmds.ls(items, fl=False)
    deformables = set()
    for item in items_flat:
        print(f'item: {item}')
        parts = item.split('.')
        if len(parts) >= 1:
            deformables.add(parts[0])
        else:
            raise NameError(f'Expected one or two parts from {item}, got: '
                            f'{parts}.')
    return list(deformables)


def has_nurbs_shape(transform: str) -> bool:
    """
    Args:
        transform: transform to check the shapes of.

    Returns:
        True if given transform has a NURBs typed shape, False otherwise.
    """
    shapes = cmds.listRelatives(transform, s=True)
    return any([cmds.objectType(shape) == MayaShape.NURBS_CURVE
                for shape in shapes])
