from maya import cmds

from smks_core.src.maya.core.nodes.attributes import (
    connect_transform_attributes, connect_attributes, DECOMPOSED_MATRIX)
from smks_core.src.maya.core.nodes.constraint_utils import (matrix_constraint,
                                                            drive_local_matrix,
                                                            drive_world_matrix)
from smks_core.src.maya.core.nodes.dag.transforms.utils import (
    get_local_matrix, set_world_matrix, reset_local_transform)
from smks_core.src.maya.core.nodes.scene_utils import ensure_no_cycles
from smks_core.src.maya.core.nodes.transform_utils import (get_world_matrix,
                                                           check_matrices_are_identical)
from smks_core.src.smks_utils.maths import (similar_float_lists,
                                            compare_list_values, AXES)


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
    test_matrix = [1, .5, 0, 0, .5, 1, 0, 0, 0, 0, 1, 0, 1, 2, 3, 1]

    connected_follower = cmds.createNode("transform",
                                         n="test_connected_follower")

    dag_matrix_follower = cmds.createNode("transform", n="test_follower")
    matrix_follower = cmds.createNode("transform",
                                      n="test_matrix_follower")

    connect_transform_attributes(leader, connected_follower, DECOMPOSED_MATRIX)

    connect_attributes(f"{leader}.matrix",
                       f"{matrix_follower}.offsetParentMatrix")
    reset_local_transform(matrix_follower)

    drive_local_matrix(leader, dag_matrix_follower)

    cmds.xform(leader, ws=True, matrix=test_matrix)

    assert all(compare_list_values(get_world_matrix(leader), test_matrix))
    assert all(compare_list_values(get_world_matrix(dag_matrix_follower),
                                   test_matrix))
    assert all(compare_list_values(get_world_matrix(matrix_follower),
                                   test_matrix))
    assert all(compare_list_values(get_world_matrix(connected_follower),
                                   test_matrix))
    assert not all(compare_list_values(get_local_matrix(dag_matrix_follower),
                                       get_local_matrix(leader)))


def test_offset_parent_matrix_connections_gives_same_result_as_constraints():
    leader_parent = cmds.createNode("transform", n="test_leader_parent")
    leader = cmds.createNode("transform", n="test_leader", p=leader_parent)

    test_matrix = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 1, 2, 3, 1]
    set_world_matrix(leader_parent, test_matrix)

    follower = cmds.createNode("transform", n="test_follower")
    drive_world_matrix(leader, follower)
    # assert all(compare_list_values(get_world_matrix(leader), test_matrix))
    # assert all(compare_list_values(get_world_matrix(follower), test_matrix))
    assert all(compare_list_values(get_world_matrix(follower),
                                   get_world_matrix(leader)))