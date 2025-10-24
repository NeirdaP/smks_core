from maya import cmds

from smks_core.src.smks_utils.python.object_types import check_type


def get_connected_constraints(transform: str):
    check_type(transform, str)
    incoming_constraints = cmds.listConnections(
            transform, s=True, d=False, type='constraint') or []
    return list(set(incoming_constraints))
