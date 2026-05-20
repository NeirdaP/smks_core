# ─────────────────────────────────────────────────────────────
# Maya / DCC
import pytest
from maya import cmds

# ─────────────────────────────────────────────────────────────
# Project (Core)
from smks_core.src.maya.core.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform
from smks_core.src.maya.core.nodes.selection_utils import (
    get_selected_transforms_of_shape_type, get_selected_items)


def test_get_selected_transforms_of_shape_type(maya_test_scene):


    cube, cube_node = cmds.polyCube()
    cmds.select(cube, add=True)

    result_slow = get_selected_transforms_of_shape_type(MayaShapeType.MESH)
    result_fast = get_selected_items(MayaXform.TRANSFORM)
    expected = ['|pCube1', ]

    assert result_slow == expected, (f'Expected expected: {expected}, got: '
                                     f'{result_slow}.')
    assert result_fast == expected, (f'Expected expected: {expected}, got: '
                                     f'{result_fast}.')


@pytest.mark.parametrize("settings", [
    (cmds.polyCube, "f", [1, 3, 5], MayaShapeType.MESH),
    (cmds.polyCube, "vtx", [1, 3, 5], MayaShapeType.MESH),
    (cmds.polyCube, "e", [1, 3, 5], MayaShapeType.MESH),
    (cmds.circle, "cv", [1, 2, 5, 7], MayaShapeType.NURBS_CURVE)
])
def test_get_selected_items_returns_selected_vertices(maya_test_scene, settings):
    func, component_suffix, indices, item_type= settings
    test_transform = "test_transform"
    transform, make_node = func(name=test_transform)  # run cmds function
    assert transform == test_transform

    expected = [f"{test_transform}Shape.{component_suffix}[{_}]" for _ in
                indices]
    cmds.select(expected, r=True)
    result = get_selected_items(item_type)

    assert result == expected, f'Expected expected: {expected}, got: {result}.'
