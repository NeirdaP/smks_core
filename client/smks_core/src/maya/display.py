"""Display Module."""
from typing import List

from maya import cmds

from smks_core.src.logging.constants import SPACE
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.nodes.attributes.lock import (
    ensure_attrs_are_unlocked, restore_attrs_lock_state)


# from smks_core.src.maya import (ensure_attrs_are_unlocked,
#     restore_attrs_lock_state)


def get_viewport_visiblity(items: List[str], mode=0):
    """Return items' viewport visibility."""
    visible_items = []
    invisible_items = []
    invisible_ancestors = []

    for item in items:
        long_name = cmds.ls(item, long=True)[0]
        visible = cmds.getAttr(f'{long_name}.v')
        if cmds.objectType(item) == 'joint':
            if cmds.getAttr(f"{item}.drawStyle"):
                visible = False
        if visible:
            ancestors = long_name.split('|')
            if ancestors:
                for ancestor in ancestors:
                    if ancestor in invisible_ancestors:
                        visible = False
                        if item not in invisible_items:
                            invisible_items.append(item)
                    else:
                        if cmds.objExists(ancestor):
                            attr = f'{ancestor}.v'
                            if not cmds.getAttr(attr):
                                visible = False
                                if ancestor not in invisible_ancestors:
                                    invisible_ancestors.append(ancestor)

        if visible:
            if item not in visible_items:
                visible_items.append(item)
        else:
            if item not in invisible_items:
                invisible_items.append(item)

    if mode == 0:
        return visible_items
    elif mode == 1:
        return invisible_items
    elif mode == 2:
        return invisible_ancestors


def set_item_display_type(
        item, value, ignore_disabled=True, force=False,
        ignore_connected=False):
    if '.' in item:
        raise RuntimeError('Given item cannot be an attribute.')
    enabled_attr = f'{item}.overrideEnabled'
    display_type_attr = f'{item}.overrideDisplayType'

    # Unlock if required
    attr_lock_states = {}
    if force:
        attr_lock_states = ensure_attrs_are_unlocked([enabled_attr,
                                                      display_type_attr])

    cmds.setAttr(enabled_attr, True)
    # if not cmds.getAttr(enabled_attr) and force:  # not sure it is relevant
    #     cmds.setAttr(enabled_attr, True)

    if ignore_disabled:
        LOGGER.warning(f'{display_type_attr} has .overrideEnabled attribute '
                       f'off and is ignored. Use ignore_disabled=False to set '
                       f'override display type anyway.')
        return

    try:
        cmds.setAttr(display_type_attr, value)
    except Exception:
        if ignore_connected:
            pass
        else:
            raise

    # Relock if necessary
    restore_attrs_lock_state(attr_lock_states)


@undoable
def set_items_display_type(items, value=0, ignore_disabled=True, force=False,
                           ignore_connected=False):
    """Set given items' display type to new_value."""
    for item in items:
        LOGGER.debug(f'{SPACE}- {item}')
        shapes = cmds.listRelatives(item, shapes=True, fullPath=True)
        if shapes:
            for shape in shapes:
                LOGGER.debug(f'{SPACE * 2}- {shape}')
                set_item_display_type(
                    shape, value,
                    ignore_disabled=ignore_disabled,
                    force=force, ignore_connected=ignore_connected)
        else:
            set_item_display_type(
                item, value,
                ignore_disabled=ignore_disabled,
                force=force, ignore_connected=ignore_connected)


def get_items_with_display_type():
    display_type_attrs = cmds.ls('*.overrideDisplayType')
    items = []
    for full_attr in display_type_attrs:
        item, attr = full_attr.split('.')
        if attr != 'overrideDisplayType':
            raise RuntimeError(f'Unexpected attribute name: {attr}')
        items.append(item)
    return items


def reset_items_display_type(search=2, replace=0, ignore_disabled=True):
    items = get_items_with_display_type()
    reset_items = []
    for item in items:
        attr = f'{item}.overrideDisplayType'
        if cmds.getAttr(attr) == search:
            set_item_display_type(item, replace,
                                  ignore_disabled=ignore_disabled)
            reset_items.append(item)
    return reset_items
