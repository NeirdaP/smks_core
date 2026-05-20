from maya import cmds

from smks_core.src.maya.core.maths_utils import compare_matrices
from smks_core.src.maya.core.nodes.constraint_utils import (matrix_constraint,
                                                            drive_local_matrix)
from smks_core.src.maya.core.nodes.dag.transforms.utils import get_local_matrix
from smks_core.src.maya.core.nodes.scene_utils import ensure_no_cycles
from smks_core.src.maya.core.nodes.transform_utils import get_world_matrix
from smks_core.src.smks_utils.maths import (similar_float_lists,
                                            compare_list_values)


def test_matrix_constraint(maya_test_scene):
    group1 = cmds.createNode("transform", name="group1")
    group2 = cmds.createNode("transform", name="group2")
    transform1 = cmds.createNode("transform", name="transform1", parent=group1)
    transform2 = cmds.createNode("transform", name="transform2", parent=group2)
    matrix_constraint(transform1, transform2)

    test_translation = (1, 2, 3)
    cmds.xform(transform1, ws=True, t=test_translation)
    translation2 = cmds.xform(transform2, q=True, ws=True, t=True)
    similar_float_lists(translation2, test_translation)

    ensure_no_cycles()


def test_drive_local_matrix(maya_test_scene):
    leader_parent = cmds.createNode("transform", n="test_leader_parent")
    leader = cmds.createNode("transform", n="test_leader",
                             p=leader_parent)
    test_matrix = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 1, 2, 3, 1]
    cmds.xform(leader, ws=True, matrix=test_matrix)
    follower = cmds.createNode("transform", n="test_follower")
    drive_local_matrix(leader, follower)
    assert all(compare_list_values(get_world_matrix(leader), test_matrix))
    assert all(compare_list_values(get_world_matrix(follower), test_matrix))
    assert not all(compare_list_values(get_local_matrix(follower),
                                       get_local_matrix(leader)))
