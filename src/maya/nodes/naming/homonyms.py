from maya import cmds
from pymel import core as pm

from smks_core.src.linguistics.english.morphology.plural import plural
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.naming.exceptions import HomonymsError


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


def get_homonyms(name: str):
    return cmds.ls(name)


def check_homonyms(name: str):
    homonyms = get_homonyms(name)
    homonyms_amount = len(homonyms)
    if homonyms_amount != 1:
        _plural = plural(homonyms)
        _plural2 = plural(homonyms, singular_noun='match')
        raise HomonymsError(f"{len(homonyms)} item{_plural} match{_plural2} "
                            f"name: '{name}'.")
    return True


def find_homonyms_inside_lists(list1, list2):
    long_list1 = []
    short_list1 = []
    long_list2 = []
    short_list2 = []
    for i1, i2 in zip(list1, list2):
        long_list1.append(cmds.ls(i1, ln=True))
        long_list2.append(cmds.ls(i2, ln=True))
        short_list1.append(cmds.ls(i1, sn=True))
        short_list2.append(cmds.ls(i2, sn=True))
    items1 = cmds.ls(list1, sn=True)
    short_items1 = []
    for item1 in items1:
        short_items1.append(item1.split('|')[-1])
    items2 = cmds.ls(list2, sn=True)
    short_items2 = []
    homonyms = []
    for item2 in items2:
        short_items2.append(item2.split('|')[-1])
        if items2 in short_items1:
            LOGGER.info('One homonym has been found!')
            homonyms.append(items2)
    return homonyms


def sort_homonyms():
    typed_homonyms = get_scene_homonyms(by_type=True)
    types_amount = len(typed_homonyms)
    sets = []
    homonyms = 0
    for item_type, items in typed_homonyms.items():
        homonyms += len(items)
        set_name = f'{item_type}_homonyms_set'
        if cmds.objExists(set_name):
            cmds.sets(clear=set_name)
            cmds.sets(items, addElement=set_name)
        else:
            cmds.sets(items, n=set_name)
        sets.append(set_name)
    if sets:
        string_list = '\n- '.join(sets)
        message = (f'{homonyms} items of {types_amount} different types have '
                   f'been found in the scene and sorted into the following '
                   f'sets:\n- {string_list}'
                   f'\nPlease start by renaming the transform homonyms first.')
    else:
        cmds.delete(cmds.ls('*homonyms_set'))
        message = 'Well Done!\nNo homonyms in the scene :)'
    return message
