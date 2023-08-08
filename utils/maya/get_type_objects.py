"""Get Type Objects Module."""
import pymel.core as pm

from smks_core.utils.maya.shapes import SHAPE_TYPES


def get_items_of_type(object_type, items=[]):
    """Return a list of transform with shapes of type 'object_type'."""
    if not items:
        items = pm.ls(type=object_type)
    items_of_type = []
    for item in items:
        # item_type = maya.cmds.objectType(item)
        if item.type() == object_type:
            transform = item.getParent()
            if item.type() in SHAPE_TYPES:
                items_of_type.append(transform)
            else:
                items_of_type.append(item)
        elif item.type() == 'transform':
            for shape in item.getShapes():
                if shape.type() == object_type and item not in items_of_type:
                    items_of_type.append(item)
    return items_of_type


def get_selected_curves():
    """Return a list of selected nurbs curve items."""
    return get_items_of_type('nurbsCurve')
