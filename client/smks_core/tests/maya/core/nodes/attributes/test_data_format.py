
import maya.cmds as cmds
import pytest

from smks_core.src.maya.core.nodes.attributes.data_format import Attribute


class TestAttribute:
    def test_valid_node_and_attribute(self, test_cube):
        attr = Attribute(test_cube, "translateX")
        assert attr.node == test_cube
        assert attr.attribute_name == "translateX"
        assert str(attr) == f"{test_cube}.translateX"
        assert repr(attr) == f"{test_cube}.translateX"

    def test_missing_node_raises(self):
        with pytest.raises(RuntimeError):
            Attribute("nonExistentNode", "translateX")

    def test_ambiguous_node_raises(self):
        # True ambiguity requires the same short name under different parents
        parent_a = cmds.group(name="parentA", em=True)
        parent_b = cmds.group(name="parentB", em=True)
        cmds.group(name="ambigChild", em=True, parent=parent_a)
        cmds.group(name="ambigChild", em=True, parent=parent_b)
        try:
            with pytest.raises(RuntimeError):
                Attribute("ambigChild", "translateX")
        finally:
            cmds.delete("parentA", "parentB")

    def test_missing_attribute_raises(self, test_cube):
        with pytest.raises(RuntimeError):
            Attribute(test_cube, "nonExistentAttr")

    def test_str_format(self, test_cube):
        attr = Attribute(test_cube, "visibility")
        assert "." in str(attr)
        node, attribute = str(attr).split(".", 1)
        assert node == test_cube
        assert attribute == "visibility"
