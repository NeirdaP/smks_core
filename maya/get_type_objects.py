"""Get Type Objects Module."""
from typing import List, Union

import pymel.core as pm
from pymel.core.nodetypes import Transform, Joint

from smks_core.maya.nodes.shapes.constants import SHAPE_TYPES


def get_items_of_type(shape_type,
                      items: list=None) -> List[Union[Transform, Joint]]:
    """
    Args:
        shape_type:
        items: optional list of items. If None, all scene nodes are evaluated.

    Returns:
        list of transform with shapes of type 'object_type'.
    """
    if not items:
        items = pm.ls(type=shape_type)

    items_of_type = []
    for item in items:
        # item_type = maya.cmds.objectType(item)
        if item.type() == shape_type:
            if item.type() in SHAPE_TYPES:
                transform = item.getParent()
                items_of_type.append(transform)
            else:
                items_of_type.append(item)
        elif item.type() == 'transform':
            for shape in item.getShapes():
                if shape.type() == shape_type and item not in items_of_type:
                    items_of_type.append(item)
    return items_of_type


def get_selected_curves():
    """Return a list of selected nurbs curve items."""
    return get_items_of_type('nurbsCurve')
