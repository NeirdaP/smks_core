from maya import cmds

from smks_core.src.maya.core.nodes.constraint_utils import matrix_constraint
from smks_core.src.maya.core.nodes.scene_utils import ensure_no_cycles
from smks_core.src.smks_utils.maths import similar_float_lists


def test_matrix_constraint(maya_scene):
    group1 = cmds.createNode("transform", name="group1")
    group2 = cmds.createNode("transform", name="group2")
    transform1 = cmds.createNode("transform", name="transform1",
                                 parent=group1)
    transform2 = cmds.createNode("transform", name="transform2",
                                 parent=group2)
    matrix_constraint(transform1, transform2)

    test_translation = (1, 2, 3)
    cmds.xform(transform1, ws=True, t=test_translation)
    translation2 = cmds.xform(transform2, q=True, ws=True, t=True)
    similar_float_lists(translation2, test_translation)

    ensure_no_cycles()
