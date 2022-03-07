import pymel.core as pm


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
