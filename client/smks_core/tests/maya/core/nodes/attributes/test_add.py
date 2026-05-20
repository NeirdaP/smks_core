import pytest
from maya import cmds

from smks_core.src.maya.core.nodes.attributes import (BoolAttr, Double3Attr,
                                                      StringAttr)
from smks_core.src.maya.core.nodes.attributes.add import (add_attr,
                                                          _resolve_parents,
                                                          _resolve_types)
from smks_core.src.maya.core.nodes.attributes.enums import MayaAttributeType


def test_resolve_types(maya_test_scene):
    children = [BoolAttr("first"), Double3Attr("second"), StringAttr("third")]
    resolved_attr_length = len(children)
    resolved_types = _resolve_types(MayaAttributeType.COMPOUND,
                                    resolved_attr_length, children=children)
    assert resolved_types == [MayaAttributeType.COMPOUND,
                              MayaAttributeType.BOOL,
                              MayaAttributeType.DOUBLE3,
                              MayaAttributeType.DOUBLE,
                              MayaAttributeType.DOUBLE,
                              MayaAttributeType.DOUBLE,
                              MayaAttributeType.STRING
                              ]


def test_resolve_parents(maya_test_scene):
    types = [MayaAttributeType.COMPOUND,
             MayaAttributeType.BOOL,
             MayaAttributeType.DOUBLE3,
             MayaAttributeType.DOUBLE,
             MayaAttributeType.DOUBLE,
             MayaAttributeType.DOUBLE,
             MayaAttributeType.STRING
             ]
    compound_attr = "compound_attr"
    double_3_attr = "double3_child_attr"
    double_attr = "double_child_attr"
    lns = [compound_attr, "bool_child_attr", double_3_attr,
           f"{double_attr}X", f"{double_attr}Y", f"{double_attr}Z",
           "string_child_attr"]
    resolved_parents = _resolve_parents(types, lns, root_parent=None)

    assert resolved_parents == [None, compound_attr, compound_attr,
                                double_3_attr, double_3_attr, double_3_attr,
                                compound_attr]


@pytest.mark.parametrize("attribute_type", list(MayaAttributeType))
def test_add_attr(maya_test_scene, attribute_type: MayaAttributeType):
    transform_name = "test_transform"
    attribute_name = "test_attribute"
    test_transform = cmds.createNode("transform", n=transform_name)

    expected_type = attribute_type.value

    if attribute_type is MayaAttributeType.ENUM:
        kwargs = {"en": "one:two:three:four"}
    elif attribute_type is MayaAttributeType.COMPOUND:
        kwargs = {"children": [BoolAttr("first"),
                               Double3Attr("second"),
                               StringAttr("third")]}
    else:
        kwargs = {}

    print(f"kwargs: {kwargs}")
    print(f"add_attr('{test_transform}', {attribute_type}, '{attribute_name}',"
          f" **{kwargs})")
    new_attr = add_attr(test_transform, attribute_type, attribute_name,
                        **kwargs)
    print(f"{new_attr=}")

    assert cmds.objExists(new_attr)
    assert new_attr == f"{transform_name}.{attribute_name}"
    # assert cmds.objectType(new_attr) == expected_type
    attribute_type = cmds.addAttr(new_attr, q=True, at=True)
    if attribute_type == "typed":
        attribute_type = cmds.addAttr(new_attr, q=True, dt=True)
        if (isinstance(attribute_type, (list, tuple))
                and len(attribute_type) == 1):
            attribute_type = attribute_type[0]

    assert attribute_type == expected_type
