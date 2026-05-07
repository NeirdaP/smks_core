import traceback

from maya import cmds

from smks_core.src.maya.core.decorators import undoable
from smks_core.src.maya.core.nodes.dag.shapes.utils import display_shapes


@undoable
def toggle_shapes_from_set_visibility(selected_set=None, state=False):
    cmds.undoInfo(openChunk=True)
    try:
        if not selected_set:
            selected_sets = cmds.ls(sl=True, type='objectSet')
            if not selected_sets:
                print("Please provide a set to hide members shapes")
                return False

        success = True
        for selected_set in selected_sets:
            items = cmds.sets(selected_set, query=True)
            if type(items) in (list, str, str):
                success = display_shapes(items=items, state=state)
            else:
                print("Unrecognized items {}".format(items))
        return success
    except Exception:
        traceback.print_exc()
    cmds.undoInfo(closeChunk=True)


def hide_shapes_from_set(selected_set=None):
    return toggle_shapes_from_set_visibility(
        selected_set=selected_set, state=False)


def show_shapes_from_set(selected_set=None):
    return toggle_shapes_from_set_visibility(
        selected_set=selected_set, state=True)
