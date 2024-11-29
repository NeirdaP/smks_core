from pymel import core as pm

from smks_core.logging import LOGGER


def parent_transforms(child, parent, unlock=False):
    """
    Parent Maya transforms nodes.
    Set unlock to True to unlock the child before parenting nodes.
    :param child: (pm.nt.Transform, pm.nt.Joint)
    :param parent: (pm.nt.Transform, pm.nt.Joint)
    :param unlock: (bool)
    """
    LOGGER.info(f'child: {child}')
    lock = pm.lockNode(child, q=True, lock=True)[0]
    assert isinstance(lock, bool), f'Expected a boolean value, got: {lock}'
    if lock and unlock:
        pm.lockNode(child, lock=False)
    pm.parent(child, parent)
    if lock:
        LOGGER.info(f'lock: {lock}')
        pm.lockNode(child, lock=lock)
