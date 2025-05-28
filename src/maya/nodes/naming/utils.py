"""Names Module."""
from typing import List

from maya import mel
from maya import cmds
from pymel import core as pm

from smks_core.src.logging import LOGGER

from smks_core.src.maya.ui.messages import mPrint


def get_base_name(item):
    """
    Return a basename composed of item's 2 first name parts Can also be parsed
    and split by: print '12_'.isdigit() -> True.
    """
    short_name = get_item_short_name(item)
    base_name = '_'.join(short_name.split('_')[:2])
    return base_name


def resolve_name(name):
    """
    Return a resolved name.

    that does not clash with any other name from the current scene.
    """
    short_name = name.split('|')[-1]
    if not cmds.objExists(short_name):
        return short_name
    i = 1
    resolved_name = str(short_name)
    while cmds.objExists(resolved_name):
        resolved_name = '{}{}'.format(short_name, i)
        i += 1
    if not resolved_name:
        raise NameError('Unable to resolve name {}'.format(name))
    return resolved_name


# item name -------------------------------------------------------------------
def get_namespaces_from_items(items):
    """Return Given Items' namespaces."""
    items_namespaces = []
    if items:
        for item in items:
            char_namespaces = get_namespaces_from_item(item)
            if char_namespaces:
                if char_namespaces not in items_namespaces:
                    items_namespaces.append(char_namespaces)
    else:
        LOGGER.error('No item provided to get namespaces from')
    return items_namespaces


def remove_namespaces_from_maya_name(name):
    """
    :param name: maya name
    :return: the same name without namespaces
    :rtype: str
    """
    return '|'.join([part.rsplit(':', 1)[-1] for part in name.split('|')])


def get_item_short_name(item: str=None):
    """Return the short name of the object (may contain namespaces though)."""
    if not item:
        raise ValueError(f'Expected a node name, got: {item}')

    name_parts = item.split('|')
    if not name_parts:
        LOGGER.error("Unable to get any short name from selection.")

    short_name = name_parts[-1]
    return short_name


def get_name_parts_from_item(item=None, part=None):
    """
    Return a list of name parts or the core name of the object
    (without namespace).
    """
    if not item:
        message = 'No item given to get name parts from.'
        mPrint(message)
        raise NameError(message)

    item_short_name = get_item_short_name(item)

    name_parts = item_short_name.split(':')
    if not name_parts:
        raise NameError()
    core_name = name_parts[-1]
    namespaces = name_parts[:-1]

    if part == 'core':
        return core_name
    elif part == 'namespace':
        return namespaces


def get_namespaces_from_item(item=None):
    """Return a list of namespaces.

    :return: list of namespaces
    :rtype: list
    """
    if not item:
        message = 'No item given to get namespace from.'
        mPrint(message)
        raise NameError(message)

    namespaces = get_name_parts_from_item(item=item, part='namespace')

    if not namespaces:
        mel.eval('warning("Unable to get any namespace from selection.");')

    return namespaces


def get_core_name_from_item(item=None):
    """Return the short name without any namespace."""
    if not item:
        message = 'No item given to get core name from.'
        mPrint(message)
        raise NameError(message)

    core_name = get_name_parts_from_item(item=item, part='core')
    return core_name


def get_pattern_from_name_parts(namespaces=[], core_name=''):
    name_parts = list(namespaces)
    name_parts.append(core_name)

    if name_parts:
        return ':'.join(name_parts)
    else:
        return None


def get_replaced_items(items: List, search: str, replace: str):
    if not items:
        mPrint("items argument can not be empty!")

    for item in items:
        if not cmds.objExists(item):
            mPrint(f"Item: '{item}' doesn't exist!")

    if not search and not replace:
        mPrint("Both search and replace are empty! select_replaced_items() "
               "aborted.")

    replaced_items = []
    for item in items:
        new_item = item.replace(search, replace)
        replaced_items.append(new_item)
    return replaced_items


def check_item_candidate(item_candidate):
    valid_candidates = cmds.ls(item_candidate, sn=True)

    if valid_candidates:
        return len(valid_candidates)
    else:
        return 0


def swap_name_parts(
        items, search_part=0, swap_part=1, search_strings=('l', 'r')):
    """Swap first name particle with second one if side comes first."""
    rename = 0
    for item in items:
        name_parts = item.split('_')

        new_name_parts = []
        for name_part in name_parts:
            new_name_parts.append(name_part)

        if name_parts[search_part] in search_strings:
            new_name_parts[search_part] = name_parts[swap_part]
            new_name_parts[swap_part] = name_parts[search_part]

        new_name = '_'.join(new_name_parts)

        if new_name != item:
            cmds.rename(item, new_name)
            rename += 1
    return rename


def get_items_from_name_pattern(name_pattern):
    items = cmds.ls(name_pattern, sn=True)
    return items


def get_list_from_mel_string_array(string_array):
    new_list = string_array.split(' ')
    return new_list


def filter_name(name, show_namespace=True, search_replace={}):
    """."""
    filtered_name = ''
    if not show_namespace:
        filtered_name = name.split(':')[-1]

    if search_replace:
        for search, replace in search_replace.items():
            filtered_name = filtered_name.replace(search, replace)

    return filtered_name


def derivate_name(name, replace, search_list=('skin', 'jnt')):
    """Derive name."""
    for search in search_list:
        replaced_name = name.replace(search, replace)
        if replaced_name != name:
            return replaced_name
    return None


def remove_all_namespaces():
    cmds.namespace(setNamespace=':')
    namespaces = cmds.namespaceInfo(listOnlyNamespaces=True, recurse=True)
    if namespaces:
        for ns in namespaces:
            if ns not in ('UI', 'shared'):
                cmds.namespace(removeNamespace=ns, mergeNamespaceWithRoot=True)


def split_name_to_digits(name):
    """
    Split a name when digits sequence occur
    :return: list of non-numeric and numeric sequences from given name
    :rtype: list
    """
    name_parts = []
    current_part = ''
    for i, character in enumerate(name):
        if i:
            last_character = name[i - 1]
            if character.isdigit():
                # if last character was not a digit
                if not last_character.isdigit():
                    # reinitialize current_part
                    name_parts.append(current_part)
                    current_part = ''
            else:
                # if last character was a digit
                if last_character.isdigit():
                    # reinitialize current_part
                    name_parts.append(current_part)
                    current_part = ''
        current_part += character
    if current_part:
        name_parts.append(current_part)

    return name_parts


def get_short_name(item):
    item_short = item.split('|')[-1]
    if len(pm.ls(item_short)) > 1:
        raise RuntimeError(f'More than one item matches item short name: '
                           f'{item_short}')
    return item_short
