"""Clean Module."""

# Maya
from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER

# Maya
from smks_core.src.maya.core.decorators import undoable
from smks_core.src.maya.ui.viewports import get_viewport_visiblity
from smks_core.src.maya.get_type_objects import get_items_of_type
from smks_core.src.maya.core.nodes.scene_utils import delete_unused_nodes
from smks_core.src.maya.core.plugins import wipe_plugins


def clean_scene():
    """Clean Scene."""
    delete_unused_nodes()
    wipe_plugins()


def get_hidden_items(items=[], children=False, object_type=None):
    """Get Hidden Items."""
    search_items = []
    for item in items:
        search_items.append(item)
        if children:
            search_items.extend(cmds.listRelatives(item, fullPath=True,
                                                 allDescendents=True))
    search_items = list(set(search_items))
    LOGGER.debug('search_items:')
    for item in search_items:
        LOGGER.debug('{}- {}'.format(SPACE, item))

    if object_type:
        type_objects = get_items_of_type(shape_type=object_type,
                                         items=search_items)
        LOGGER.debug('type_objects:')
        for item in type_objects:
            LOGGER.debug('- [{}]: {}'.format(cmds.objectType(item), item))
        # invisible_items = cmds.ls(type_objects, iv=True, type='transform')
        invisible_items = get_viewport_visiblity(type_objects, mode=1)
        invisible_ancestors = get_viewport_visiblity(type_objects, mode=2)
        return invisible_items + invisible_ancestors
    else:
        return cmds.ls(search_items, iv=True, type='transform')


@undoable
def delete_hidden_items(items=[], children=False, object_type=None):
    """
    Delete Hidden Items.

    Delete Every hidden item from the scene
    optional: Specify an object_type to filter items to delete by item type.
    """
    stored_selection = cmds.ls(sl=True)
    cmds.select(clear=True)
    hidden_items = get_hidden_items(
        items, children=children, object_type=object_type)
    for item in hidden_items:
        if cmds.objExists(item):
            LOGGER.debug('{}- Deleting item {} ({})...'.format(
                SPACE, item, cmds.objectType(item)))
            cmds.delete(item)
    cmds.select(stored_selection, replace=True)
