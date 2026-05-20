from maya import cmds

from smks_core.src.maya.core.nodes.dag.shapes.nurbs_curves.utils import (
    get_curve_cv_positions)


def test_get_curve_cv_positions(maya_test_scene):
    circle, make_circle_node = cmds.circle(n="test_circle")
    cv_positions = get_curve_cv_positions(circle)
    for cv in cv_positions:
        print(cv)
    assert cv_positions
