from maya import cmds

import pymel.core as pm

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.logging.indent import Indent


def get_set_members(set_name, recursive=True, recursive_members=[]):
    """
    Return a list of all members of the given set, including sub set nested
    members
    """

    # members = pm.sets(set_name, q=True)
    # if recursive:
    #     set_members = pm.ls(members, type='objectSet')
    #     recursive_members.extend([_ for _ in members if _ not in set_members])
    #     for set_member in set_members:
    #         recursive_members.extend(
    #             get_set_members(
    #                 set_member,
    #                 recursive=recursive,
    #                 recursive_members=recursive_members))
    #     return recursive_members
    # else:
    #     return members

    pm.select(set_name)
    set_members = pm.ls(sl=True)
    pm.select(clear=True)
    return set_members


def get_containing_sets(item=None):
    if not item:
        item = cmds.ls(sl=True)[0]

    all_sets = cmds.ls(type='objectSet')

    containing_sets = []
    for selection_set in all_sets:
        if cmds.sets(item, im=selection_set):
            containing_sets.append(selection_set)

    if not containing_sets:
        LOGGER.info('No selection set holds item {}'.format(item))
    else:
        plural = ' is'
        if len(containing_sets) > 1:
            plural = 's are'
        LOGGER.info('{} selection set{} containing member {}'.format(
            len(containing_sets), plural, item))
    return containing_sets


def get_non_set_members_by_pattern(
        patterns=('*anim', 'facial:*anim'), select=False, indent=0):
    ind = Indent(indent)
    non_set_members = []
    for anim in cmds.ls(patterns):
        containing_sets = get_containing_sets(anim)
        if not containing_sets:
            non_set_members.append(anim)
    if select:
        cmds.select(non_set_members, r=True)

    return non_set_members
