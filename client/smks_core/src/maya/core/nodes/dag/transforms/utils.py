from maya.api import OpenMaya as om


def reset_local_transform(node: str) -> None:
    sel = om.MSelectionList()
    sel.add(node)
    om.MFnTransform(sel.getDagPath(0)).setTransformation(om.MTransformationMatrix())
