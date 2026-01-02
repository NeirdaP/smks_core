# ─────────────────────────────────────────────────────────────
# Maya / DCC
from maya import cmds


# ─────────────────────────────────────────────────────────────
# Project (Core)
from smks_core.src.maya.core.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.core.nodes.selection_utils import (
    get_selected_items_of_shape_type)


def test_get_selected_items_of_shape_type(maya_scene):


    cube, cube_node = cmds.polyCube()
    cmds.select(f'{cube}.f[1]', f'{cube}.f[3:5]', add=True)

    result = get_selected_items_of_shape_type(MayaShapeType.MESH)
    expected = [f'{cube}.f[1]', f'{cube}.f[3:5]']

    assert result == expected, f'Expected expected: {expected}, got: {result}.'
