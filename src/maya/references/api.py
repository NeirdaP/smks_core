from maya import cmds
from maya.api import OpenMaya

from smks_core.src.logging.singletons import LOGGER


def is_referenced(maya_node: str) -> bool:
    """

    Args:
        maya_node: name of an existing maya node.

    Returns:
        True if maya_node is referenced or False if not.

    """
    maya_nodes = cmds.ls(maya_node)
    assert len(maya_nodes) == 1, (f'More than one maya node matches name:'
                                  f' {maya_node}.')

    msl = OpenMaya.MSelectionList()
    msl.add(maya_node)
    obj = msl.getDependNode(0)
    mfn = OpenMaya.MFnDependencyNode(obj)
    return mfn.isFromReferencedFile


def unparent_referenced_relatives(item) -> list:
    """
    Un-parent any referenced relative of item. Referenced nodes prevent their
    parent to be deleted which compromises the autorig rebuild function.
    Args:
        item:

    Returns:
        amount of referenced relatives un-parented.

    """
    relatives = cmds.listRelatives(item, children=True, fullPath=True)
    referenced_relatives = []
    if relatives:
        for relative in relatives:
            if is_referenced(relative):
                LOGGER.warning(f'Un-parenting referenced item {relative}, '
                               f'from {item}.')
                referenced_relatives += cmds.parent(relative, world=True)
    return referenced_relatives
