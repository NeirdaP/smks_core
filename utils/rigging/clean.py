"""Clean Module."""
import maya.cmds
import logging
from supa.tools.lib.py_tools.maya import display, scene, get_type_objects

SPACE = ' ' * 4


def clean_item(item):
    """Clean Item."""
    logger = logging.getLogger('clean_item')
    logger.setLevel(logging.DEBUG)

    maya.cmds.loadPlugin('objExport.mll')


def clean_items(items):
    """Clean Items."""
    for item in items:
        clean_item(item)


def clean_scene():
    """Clean Scene."""
    scene.delete_unused_nodes()
    scene.wipe_plugins()


def get_hidden_items(items=[], children=False, object_type=None):
    """Get Hidden Items."""
    search_items = []
    for item in items:
        search_items.append(item)
        if children:
            search_items.extend(
                maya.cmds.listRelatives(
                    item, fullPath=True, allDescendents=True))
    search_items = list(set(search_items))
    logging.info('search_items:')
    for item in search_items:
        logging.info('{}- {}'.format(SPACE, item))

    if object_type:
        type_objects = get_type_objects.get_items_of_type(
            object_type=object_type, items=search_items)
        logging.info('type_objects:')
        for item in type_objects:
            logging.info('- [{}]: {}'.format(maya.cmds.objectType(item), item))
        # invisible_items = maya.cmds.ls(type_objects, iv=True, type='transform')
        invisible_items = display.get_viewport_visiblity(
            type_objects, mode=1)
        invisible_ancestors = display.get_viewport_visiblity(
            type_objects, mode=2)
        return invisible_items + invisible_ancestors
    else:
        return maya.cmds.ls(search_items, iv=True, type='transform')


def delete_hidden_items(items=[], children=False, object_type=None):
    """
    Delete Hidden Items.

    Delete Every hidden item from the scene
    optionnal: Specify an object_type to filter items to delete by item type.
    """
    maya.cmds.undoInfo(openChunk=True)
    try:
        stored_selection = maya.cmds.ls(sl=True)
        maya.cmds.select(clear=True)
        hidden_items = get_hidden_items(
            items, children=children, object_type=object_type)
        for item in hidden_items:
            if maya.cmds.objExists(item):
                logging.debug('{}- Deleting item {} ({})...'.format(
                    SPACE, item, maya.cmds.objectType(item)))
                maya.cmds.delete(item)
        maya.cmds.select(stored_selection, replace=True)
    finally:
        maya.cmds.undoInfo(closeChunk=True)
