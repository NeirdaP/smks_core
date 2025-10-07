from maya import cmds

from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
from smks_core.tests.maya.maya_fixtures import maya_scene


def test_get_selected_items_of_shape_type(maya_scene):
    from smks_core.src.maya.scene._selection import (
        get_selected_items_of_shape_type)

    cube, cube_node = cmds.polyCube()
    cmds.select(f'{cube}.f[1]', f'{cube}.f[3:5]', add=True)

    result = get_selected_items_of_shape_type(MayaShapeType.MESH)
    expected = [f'{cube}.f[1]', '{cube}.f[3:5]']

    assert result == expected, f'Expected expected: {expected}, got: {result}.'
