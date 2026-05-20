from maya import cmds

from smks_core.src.maya.core.nodes.sets_utils import get_flat_set_members


def test_get_flat_set_members(maya_test_scene):
    transform_a = cmds.createNode("transform", n="transform_a")
    set_a = cmds.sets(transform_a, n="set_a")

    transform_b = cmds.createNode("transform", n="transform_b")
    set_b = cmds.sets(transform_b, n="set_b")

    transform_c = cmds.createNode("transform", n="transform_c")
    set_c = cmds.sets(transform_c, n="set_c")

    global_set = cmds.sets(set_a, set_b, set_c, n="global_set")

    expected_members = [transform_a, transform_b, transform_c]
    flat_set_members = get_flat_set_members(global_set)

    assert len(flat_set_members) == len(expected_members)
    for member in expected_members:
        assert member in flat_set_members
