# ─────────────────────────────────────────────────────────────
# Standard library
from typing import Type
import pytest

# ─────────────────────────────────────────────────────────────
# Maya / DCC
from maya import cmds
import pymel.core as pm

# Core - Maya
from smks_core.src.maya.core.nodes.attributes import (NewAttributeSettings,
                                                      EnumAttr, SeparatorAttr,
                                                      BoolAttr, Double3Attr,
                                                      StringAttr, CompoundAttr)
from smks_core.src.maya.core.nodes.attributes.constants import (
    NEW_ATTRIBUTE_SETTING_TYPES)
from smks_core.src.maya.core.nodes.attributes.enums import MayaAttributeType

# ─────────────────────────────────────────────────────────────
# Project (Core)
from smks_core.src.pymel.core.nodes.attributes import (add_attr,
                                                       add_model_attribute)

# ─────────────────────────────────────────────────────────────
# Test fixtures
from smks_core.tests.conftest import maya_test_scene


@pytest.mark.parametrize("attribute_type", list(MayaAttributeType))
def test_add_attr(maya_test_scene, attribute_type: MayaAttributeType):
    transform_name = "test_transform"
    attribute_name = "test_attribute"
    test_transform = cmds.createNode("transform", n=transform_name)

    expected_type = attribute_type.value
    if attribute_type is MayaAttributeType.COMPOUND:
        expected_type = "TdataCompound"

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

    assert pm.objExists(new_attr)
    assert new_attr.name() == f"{transform_name}.{attribute_name}"
    assert new_attr.type() == expected_type


@pytest.mark.parametrize("new_attribute_settings_type",
                         NEW_ATTRIBUTE_SETTING_TYPES)
def test_add_model_attribute(
        maya_test_scene, new_attribute_settings_type: Type[NewAttributeSettings]):
    maya_node = "test_transform"
    attribute = "test_attribute"
    maya_node = cmds.createNode("transform", n=maya_node)  # test node

    kwargs = {}
    if new_attribute_settings_type is EnumAttr:
        new_attribute_settings = EnumAttr(ln=attribute,
                                          en="one:two:three:four")
    elif new_attribute_settings_type is CompoundAttr:
        new_attribute_settings = CompoundAttr(
                ln=attribute, children=[BoolAttr(ln="first"),
                                        Double3Attr(ln="second"),
                                        StringAttr(ln="third")])
    else:
        new_attribute_settings = new_attribute_settings_type(ln=attribute)

    expected_type = new_attribute_settings.attribute_type.value
    if new_attribute_settings_type is SeparatorAttr:
        expected_type = MayaAttributeType.ENUM.value
    elif new_attribute_settings_type is CompoundAttr:
        expected_type = "TdataCompound"

    new_attribute = add_model_attribute(maya_node, new_attribute_settings)
    assert pm.objExists(new_attribute)
    assert new_attribute.type() == expected_type