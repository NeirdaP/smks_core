"""Get Type Objects Module."""
import logging
import maya.cmds
from supa.tools.lib.py_tools.maya import lib


SPACE = ' ' * 4


def get_items_of_type(object_type, items=[]):
    """Return a list of transform with shapes of type 'object_type'."""
    logging.debug('Getting objects of type {}...'.format(object_type))
    if not items:
        logging.info('No items given so the entire scene will be parsed.')
        items = maya.cmds.ls(type=object_type)
    items_of_type = []
    logging.debug('Filtering {} items...'.format(len(items)))
    for item in items:
        item_type = maya.cmds.objectType(item)
        logging.debug('{}- {} ({})'.format(SPACE, item, item_type))
        if item_type == object_type:
            transform = maya.cmds.listRelatives(item, p=True, fullPath=True)[0]
            if object_type in lib.SHAPE_TYPES:
                logging.info('{}Adding transform {} to items_of_type...'.format(
                    SPACE * 2, transform))
                items_of_type.append(transform)
            else:
                items_of_type.append(item)
        elif item_type == 'transform':
            shapes = maya.cmds.listRelatives(item, shapes=True, fullPath=True)
            if shapes:
                for shape in shapes:
                    if maya.cmds.objectType(shape) == object_type:
                        if item not in items_of_type:
                            items_of_type.append(item)
    logging.debug('items_of_type: {}'.format(items_of_type))
    return items_of_type


def get_selected_curves():
    """Return a list of selected nurbs curve items."""
    return get_items_of_type('nurbsCurve')
