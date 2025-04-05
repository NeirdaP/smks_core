from typing import List

from maya import cmds

from smks_core.src.maya.nodes.xforms.enums import MayaXform


def clear_selection():
    cmds.select(clear=True)


def get_selected_transforms(ordered_selection: bool=False) -> List[str]:
    """
    Get Selected Transforms.

    Return every transform that is selected or associated with selected
    items such as components
    Return strictly selected transforms if from_components is set to False.
    """
    selected_transforms = cmds.ls(type=MayaXform.TRANSFORM.value, sl=True)
    return selected_transforms


def get_selected_joints() -> List[str]:
    """Return selected items of type joint."""
    return cmds.ls(sl=True, type=MayaXform.JOINT.value)


def activate_selection_order_tracking():
    cmds.selectPref(trackSelectionOrder=True)