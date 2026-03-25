from maya import cmds

from smks_core.src.maya.core.nodes.dag.transforms.controllers_utils import (
    is_tagged_as_controller)


def test_is_tagged_as_controller():
    test_node = cmds.createNode("transform", n="test_transform")
    test_controller_node = cmds.createNode("transform",
                                           n="test_controller_transform")
    cmds.controller(test_controller_node)
    assert not is_tagged_as_controller(test_node)
    assert is_tagged_as_controller(test_controller_node)
