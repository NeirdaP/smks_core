from smks_core.src.maya.core.nodes.attributes.utils import get_node_attrs
from smks_core.src.pymel.core.nodes.attributes.utils import (
    get_node_attrs as get_pymel_node_attrs)


def test_get_node_attrs(maya_test_scene):
    persp_cam = "perspShape"
    cmds_result = get_node_attrs(persp_cam)
    pymel_result = get_pymel_node_attrs(persp_cam)
    assert len(cmds_result) == len(pymel_result)

    for cmds_attr, py_attr in zip(cmds_result, pymel_result):
        assert cmds_attr in pymel_result
        assert type(cmds_attr) is type(py_attr)
        assert cmds_attr == py_attr
