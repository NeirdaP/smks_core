"""Names Module."""
from smks_core.logging import LOGGER
from maya import cmds as mc, mel
import pymel.core as pm
from smks_core.utils.maya import scene


SPACE = ' ' * 4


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
    if not mc.objExists(short_name):
        LOGGER.debug(
            "short_name '{}' doesn't exist yet. No need to resolve it.".format(
                short_name))
        return short_name
    i = 1
    resolved_name = str(short_name)
    while mc.objExists(resolved_name):
        resolved_name = '{}{}'.format(short_name, i)
        i += 1
    LOGGER.debug(
        "short_name '{}' already existed. Using resolved_name '{}' instead."
        .format(short_name, resolved_name))

    if not resolved_name:
        raise NameError('Unable to resolve name {}'.format(name))
    return resolved_name


# item name -------------------------------------------------------------------
def get_namespaces_from_items(items):
    """Return Given Items' namespaces."""
    items_namespaces = []
    if items:
        LOGGER.debug('items ({}):'.format(len(items)))
        for item in items:
            LOGGER.debug('{} - {}'.format(SPACE, item))
            char_namespaces = get_namespaces_from_item(item)
            if char_namespaces:
                if char_namespaces not in items_namespaces:
                    items_namespaces.append(char_namespaces)
        LOGGER.debug('items_namespaces: {}:'.format(items_namespaces))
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


def get_item_short_name(item=None):
    """Return the short name of the object (may contain namespaces though)."""
    if not item:
        LOGGER.error('No item given to get short name from.')
        return ''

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
        message = ('No item given to get name parts from.')
        scene.mPrint(message)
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
        message = ('No item given to get namespace from.')
        scene.mPrint(message)
        raise NameError(message)

    namespaces = get_name_parts_from_item(item=item, part='namespace')

    if not namespaces:
        mel.eval(
            'warning("Unable to get any namespace from selection.");')

    return namespaces


def get_core_name_from_item(item=None):
    """Return the short name without any namespace."""
    if not item:
        message = ('No item given to get core name from.')
        scene.mPrint(message)
        raise NameError(message)

    core_name = get_name_parts_from_item(item=item, part='core')
    return core_name


def get_pattern_from_name_parts(namespaces=[], core_name=''):
    LOGGER.debug('namespaces: {}'.format(namespaces))
    name_parts = list(namespaces)
    name_parts.append(core_name)
    LOGGER.debug('name_parts: {}'.format(name_parts))

    if name_parts:
        return ':'.join(name_parts)
    else:
        return None


def get_replaced_items(items=[], search='', replace=''):
    if not items:
        scene.mPrint("items argument can not be empty!")

    for item in items:
        if not mc.objExists(item):
            scene.mPrint("Item: '{}' doesn't exist!".format(item))

    if search == '' and replace == '':
        scene.mPrint(
            "Both search and replace are empty!"
            " select_replaced_items() aborted.")

    replaced_items = []
    for item in items:
        new_item = item.replace(search, replace)
        replaced_items.append(new_item)
    return replaced_items


def check_item_candidate(item_candidate):
    valid_candidates = mc.ls(item_candidate, sn=True)

    if valid_candidates:
        return len(valid_candidates)
    else:
        return 0


def swap_name_parts(
        items, search_part=0, swap_part=1, search_strings=('l', 'r')):
    """Swap first name particle with second one if side comes first."""
    rename = 0
    for item in items:
        LOGGER.debug('old_name: {}'.format(item))

        name_parts = item.split('_')

        new_name_parts = []
        for name_part in name_parts:
            new_name_parts.append(name_part)

        if name_parts[search_part] in search_strings:
            new_name_parts[search_part] = name_parts[swap_part]
            new_name_parts[swap_part] = name_parts[search_part]

        new_name = '_'.join(new_name_parts)
        LOGGER.debug('new_name: {}\n'.format(new_name))

        if new_name != item:
            mc.rename(item, new_name)
            rename += 1

    LOGGER.debug('Renamed {}/{} items'.format(rename, len(items)))
    return rename


def get_items_from_name_pattern(name_pattern):
    LOGGER.debug('listing items from name_pattern {}...'.format(name_pattern))
    items = mc.ls(name_pattern, sn=True)
    LOGGER.debug('found {} items'.format(len(items)))
    return items


def get_list_from_mel_string_array(string_array):
    new_list = string_array.split(' ')
    return new_list


def get_scene_homonyms(by_type=False):
    items = pm.ls(sn=True)

    short_items = [_.split('|')[-1] for _ in items]
    counted_items = {}
    typed = {}
    for item in items:
        short_item = item.split('|')[-1]
        amount = short_items.count(short_item)
        if amount > 1:
            if short_item not in counted_items:
                counted_items[short_item] = amount
            if item.type() not in typed:
                typed[item.type()] = []
            typed[item.type()].append(item)

    if by_type:
        return typed
    return counted_items


def get_homonyms_amount(name):
    homonyms = pm.ls(name)
    homonyms_amount = len(homonyms)
    if not homonyms_amount:
        LOGGER.debug("No item named '{}' exists in the scene".format(
            homonyms_amount))
    if homonyms_amount > 1:
        LOGGER.debug(
            "{} items share the name: '{}':".format(homonyms_amount, name))
        for homonym in homonyms:
            LOGGER.debug('{}- {}'.format(SPACE, homonym))

    return homonyms_amount


def check_homonyms(name):
    homonyms_amount = get_homonyms_amount(name)
    if homonyms_amount != 1:
        plural = False
        if homonyms_amount > 1:
            plural = True
        LOGGER.error(
            "{} item{} matches name: '{}'".format(
                homonyms_amount, 's' * plural, name))
        return False
    return True


def find_homonyms_inside_lists(list1, list2):
    long_list1 = []
    short_list1 = []
    long_list2 = []
    short_list2 = []
    for i1, i2 in zip(list1, list2):
        long_list1.append(mc.ls(i1, ln=True))
        long_list2.append(mc.ls(i2, ln=True))
        short_list1.append(mc.ls(i1, sn=True))
        short_list2.append(mc.ls(i2, sn=True))
    items1 = mc.ls(list1, sn=True)
    short_items1 = []
    for item1 in items1:
        short_items1.append(item1.split('|')[-1])
    items2 = mc.ls(list2, sn=True)
    short_items2 = []
    homonyms = []
    for item2 in items2:
        short_items2.append(item2.split('|')[-1])
        if items2 in short_items1:
            print 'One homonym has been found!'
            homonyms.append(items2)
    return homonyms


def check_namespace(namespace):
    return mc.namespace(exists=namespace)


def filter_name(name, show_namespace=True, search_replace={}):
    """."""
    filtered_name = ''
    if not show_namespace:
        filtered_name = name.split(':')[-1]

    if search_replace:
        for search, replace in search_replace.iteritems():
            filtered_name = filtered_name.replace(search, replace)

    return filtered_name


def derivate_name(name, replace, search_list=('skin', 'jnt')):
    """Derive name."""
    LOGGER.debug('derivating name {}'.format(name))
    for search in search_list:
        LOGGER.debug('{}searching for {}...'.format(SPACE, search))
        replaced_name = name.replace(search, replace)
        LOGGER.debug('{}replaced_name {}'.format(SPACE * 2, replaced_name))
        if replaced_name != name:
            return replaced_name
    return None


def remove_all_namespaces():
    mc.namespace(setNamespace=':')
    namespaces = mc.namespaceInfo(listOnlyNamespaces=True, recurse=True)
    if namespaces:
        LOGGER.debug('Found {} namespaces'.format(len(namespaces)))
        for ns in namespaces:
            LOGGER.debug('{}- {}'.format(SPACE, ns))
            if ns not in ('UI', 'shared'):
                LOGGER.debug('{}Removing namespace {}...'.format(SPACE, ns))
                mc.namespace(
                    removeNamespace=ns, mergeNamespaceWithRoot=True)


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
                LOGGER.info('{}Found digit: {}!'.format(
                    SPACE * (1), character))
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

    LOGGER.info('{}name_parts: {}'.format(SPACE * (2), name_parts))
    return name_parts


def list_namespaces():
    pm.namespace(setNamespace=':')
    namespaces = pm.namespaceInfo(listOnlyNamespaces=True, recurse=True)
    return namespaces
