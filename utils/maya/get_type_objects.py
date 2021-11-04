"""Get Type Objects Module."""
from smks_core.utils.python import logging_tools
# import maya.cmds
import pymel.core as pm
from smks_core.utils.maya import lib


SPACE = ' ' * 4
LOGGER = logging_tools.get_smks_core_logger()


def get_items_of_type(object_type, items=[]):
    """Return a list of transform with shapes of type 'object_type'."""
    LOGGER.debug('Getting objects of type {}...'.format(object_type))
    if not items:
        LOGGER.debug('No items given so the entire scene will be parsed.')
        items = pm.ls(type=object_type)
    items_of_type = []
    LOGGER.debug('Filtering {} items...'.format(len(items)))
    for item in items:
        # item_type = maya.cmds.objectType(item)
        LOGGER.debug('{}- {} ({})'.format(SPACE, item, item.type()))
        if item.type() == object_type:
            transform = item.getParent()
            if item.type() in lib.SHAPE_TYPES:
                LOGGER.debug(
                    '{}Adding transform {} to items_of_type...'.format(
                        SPACE * 2, transform))
                items_of_type.append(transform)
            else:
                items_of_type.append(item)
        elif item.type() == 'transform':
            for shape in item.getShapes():
                if shape.type() == object_type and item not in items_of_type:
                    items_of_type.append(item)
    LOGGER.debug('items_of_type: {}'.format(items_of_type))
    return items_of_type


def get_selected_curves():
    """Return a list of selected nurbs curve items."""
    return get_items_of_type('nurbsCurve')
