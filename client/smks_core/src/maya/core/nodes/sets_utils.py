import maya.cmds as cmds


def get_flat_set_members(set_name) -> list[str]:
    """
    Returns all non-set members of a Maya objectSet,
    flattening nested sets using an iterative approach.
    """
    if not cmds.objExists(set_name) or not cmds.ls(set_name, type='objectSet'):
        cmds.warning(f"'{set_name}' is not a valid objectSet.")
        return []

    result = set()
    to_process = [set_name]
    visited_sets = set()

    while to_process:
        current = to_process.pop()

        if current in visited_sets:
            continue
        visited_sets.add(current)

        members = cmds.sets(current, q=True) or []

        # Batch check which members are sets
        nested_sets = set(cmds.ls(members, type='objectSet') or [])

        for m in members:
            if m in nested_sets:
                to_process.append(m)
            else:
                result.add(m)

    return list(result)
