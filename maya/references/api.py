from maya.api import OpenMaya


def is_referenced(maya_node: str) -> bool:
    msl = OpenMaya.MSelectionList()
    msl.add(maya_node)
    obj = msl.getDependNode(0)
    mfn = OpenMaya.MFnDependencyNode(obj)
    print(mfn.isFromReferencedFile)
