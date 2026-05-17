"""Names Module."""
# Standard libraries
from __future__ import annotations

# Maya
from maya import cmds, mel

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.python import check_type

from smks_core.src.maya.core.nodes.exceptions import NodeNotFoundError

# Local Relative Imports
from .exceptions import HomonymsError


def get_short_name(item: str,
                   ensure_unique: bool=True,
                   types: str | list | tuple=None) -> str:
    """
    Args:
        item: item name
        ensure_unique: Set to True to raise en error if short name appears
        more than once in the scene.
        types: add some types to ignore shapes and only list transforms.

    Returns:
        A short name from any type of name (long or short)

    Raises:
        HomonymsError: if more than one item matches then same short name.
    """
    item_short = item.split('|')[-1]
    kwargs = {}
    if types:
        kwargs['type'] = types

    homonyms = cmds.ls(item_short, **kwargs)

    if not homonyms:
        raise NodeNotFoundError(f'Node does not exist in scene: {item_short}')

    amount = len(homonyms)
    if amount > 1:
        if ensure_unique:
            raise HomonymsError(f'Expected only one, got {amount} items '
                                f'matching {item_short=}')
        else:
            LOGGER.warning(f"ambiguous '{item_short=}' — {len(homonyms)} "
                           f"matches, returning first.")
    return homonyms[0].split('|')[-1]


def get_base_name(item: str):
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
        resolved_name = f'{short_name}{i}'
        i += 1
    if not resolved_name:
        raise NameError('Unable to resolve name {}'.format(name))
    return resolved_name


def get_namespaces_from_items(items: list[str]):
    """Return Given Items' namespaces."""
    items_namespaces = []
    if items:
        for item in items:
            char_namespaces = get_namespaces_from_item(item)
            if char_namespaces:
                if char_namespaces not in items_namespaces:
                    items_namespaces.append(char_namespaces)
    else:
        print('No item provided to get namespaces from')
    return items_namespaces


def remove_namespaces_from_maya_name(name: str) -> str:
    """
    Args:
        name: maya name

    Returns:
        the same name without namespaces
    """
    return '|'.join([part.rsplit(':', 1)[-1] for part in name.split('|')])


def get_item_short_name(item: str):
    """Return the short name of the object (may contain namespaces though)."""
    if not item:
        raise ValueError(f'Expected a node name, got: {item}')

    name_parts = item.split('|')
    if not name_parts:
        print("Unable to get any short name from selection.")

    short_name = name_parts[-1]
    return short_name


def get_name_parts_from_item(item: str=None, part: str=None):
    """
    Return a list of name parts or the core name of the object
    (without namespace).
    """
    if not item:
        message = 'No item given to get name parts from.'
        print(message)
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


def get_namespaces_from_item(item: str):
    """
    Args:
        item:

    Returns:
        list of namespaces
    """
    if not item:
        message = 'No item given to get namespace from.'
        print(message)
        raise NameError(message)

    namespaces = get_name_parts_from_item(item=item, part='namespace')

    if not namespaces:
        mel.eval('warning("Unable to get any namespace from selection.");')

    return namespaces


def get_core_name_from_item(item=None):
    """Return the short name without any namespace."""
    if not item:
        message = 'No item given to get core name from.'
        print(message)
        raise NameError(message)

    core_name = get_name_parts_from_item(item=item, part='core')
    return core_name


def get_pattern_from_name_parts(namespaces: list[str]=None, core_name: str=''):
    if namespaces is None:
        namespaces = []
    name_parts = list(namespaces)
    name_parts.append(core_name)

    if name_parts:
        return ':'.join(name_parts)
    else:
        return None


def get_replaced_items(items: list, search: str, replace: str):
    if not items:
        print("items argument can not be empty!")

    for item in items:
        if not cmds.objExists(item):
            print(f"Item: '{item}' doesn't exist!")

    if not search and not replace:
        print("Both search and replace are empty! select_replaced_items() "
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


def get_items_from_name_pattern(name_pattern):
    items = cmds.ls(name_pattern, sn=True)
    return items


def get_list_from_mel_string_array(string_array):
    new_list = string_array.split(' ')
    return new_list


def filter_name(name: str, show_namespace: bool=True,
                search_replace: dict=None):
    """."""
    filtered_name = ''
    if not show_namespace:
        filtered_name = name.split(':')[-1]

    if search_replace:
        check_type(search_replace, dict, 'search_replace')
        for search, replace in search_replace.items():
            filtered_name = filtered_name.replace(search, replace)

    return filtered_name


def remove_all_namespaces():
    cmds.namespace(setNamespace=':')
    namespaces = cmds.namespaceInfo(listOnlyNamespaces=True, recurse=True)
    if namespaces:
        for ns in namespaces:
            if ns not in ('UI', 'shared'):
                cmds.namespace(removeNamespace=ns, mergeNamespaceWithRoot=True)


def split_name_to_digits(name) -> list:
    """
    Split a name when digits sequence occurs.
    Args:
        name:

    Returns:
        list of non-numeric and numeric sequences from given name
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


# region Unused Functions
def derivate_name(name, replace, search_list=('skin', 'jnt')):
    """Derive name."""
    for search in search_list:
        replaced_name = name.replace(search, replace)
        if replaced_name != name:
            return replaced_name
    return None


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

def get_index_dict(list1: list, list2: list) -> dict[int, int]:
    """
    Return a remapping dict with corresponding indices between lists.
    Args:
        list1: e.g. ['0', '1', '2', '3', '4']
        list2: e.g. ['2', '0', '4', '3', '1']

    Returns:
        e.g. {0: 1, 1: 4, 2: 0, 3: 3, 4: 2}

    """
    assert len(list1) == len(list2)
    short_list1 = [get_short_name(_) for _ in list1]
    short_list2 = [get_short_name(_) for _ in list2]

    # make sure that short names are the same
    mismatches = [_ for _ in short_list1 if _ not in short_list2]
    if mismatches:
        print('list1, list2:')
        for i in range(max([len(list1), len(list2)])):
            print(f'\t{i}: {list1[i]}, {list2[i]}')
        raise ValueError(f'Expected same items, got {len(mismatches)} '
                         f'mismatches: {mismatches}.')
    reorder_dict = {}
    for index1, item1 in enumerate(short_list1):
        index2 = short_list2.index(item1)
        reorder_dict[index1] = index2
    return reorder_dict


def resolve_shape_name(name: str) -> str:
    """
    Args:
        name:

    Returns:
        A shape name string ending with 'Shape'
    """
    if name.endswith("Shape"):
        return name
    elif "Shape" in name:
        raise ValueError("Expected a name which either ends with, or does not "
                         f"contain 'Shape', got: {name}.")
    else:
        return f"{name}Shape"
# endregion
