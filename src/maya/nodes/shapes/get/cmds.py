from typing import List

from maya import cmds

from smks_core.src.linguistics.english.tools import print_list
from smks_core.src.maya.nodes.shapes.enums import MayaShapeType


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
    return any([cmds.objectType(shape) == MayaShapeType.NURBS_CURVE
                for shape in shapes])


def get_shape_from_transform(node: str, no_intermediate: bool=True) -> str:
    """
    If given node is a transform, return its shape
    Args:
        node: transform name
        no_intermediate: Set to True (default), to ignore intermediate shapes.

    Returns:
        shape name

    Raises:
        ValueError: if node is a transform and has more than one shape.
    """
    geometry_type = cmds.nodeType(node)
    if geometry_type in ('transform', 'joint'):
        shapes = cmds.listRelatives(node, c=True, s=True,
                                    noIntermediate=no_intermediate)
        if not len(shapes) == 1:
            raise ValueError(f'Expected exactly 1 shape for transform: '
                             f'{node}, got: {shapes}.')
        return shapes[0]
    else:
        return node
