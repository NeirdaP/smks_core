from maya import cmds
from maya.api import OpenMaya

from smks_core.logging import LOGGER


def is_referenced(maya_node: str) -> bool:

    LOGGER.info(f'maya_node: {maya_node}')
    maya_nodes = cmds.ls(maya_node)
    assert len(maya_nodes) == 1, (f'More than one maya node matches name:'
                                  f' {maya_node}.')

    msl = OpenMaya.MSelectionList()
    msl.add(maya_node)
    obj = msl.getDependNode(0)
    mfn = OpenMaya.MFnDependencyNode(obj)
    return mfn.isFromReferencedFile
