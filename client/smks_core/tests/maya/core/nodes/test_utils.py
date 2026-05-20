# ─────────────────────────────────────────────────────────────
# Maya / DCC
from maya import cmds

# ─────────────────────────────────────────────────────────────
# Project (Core)
from smks_core.src.maya.core.nodes.attributes.utils import attribute_exists
from smks_core.src.maya.core.nodes.dg import MayaDgType
from smks_core.src.maya.core.nodes.builder_utils import (
    multiply_double_attributes)


def test_multiply_double_attributes_returns_an_attribute(maya_test_scene):
    persp = 'persp'
    result = multiply_double_attributes(f'{persp}.tx', f'{persp}.ty')
    assert attribute_exists(result[0])


def test_multiply_double_attributes_returns_a_multiply_divide_node(
        maya_test_scene):
    persp = 'persp'
    result = multiply_double_attributes(f'{persp}.tx', f'{persp}.ty')
    assert cmds.objectType(result[1]) == MayaDgType.MULT_DOUBLE_LINEAR.value


def test_multiply_double_attributes_multiplies_input_attributes(
        maya_test_scene):
    persp = 'persp'
    tx_attr = f'{persp}.tx'
    ty_attr = f'{persp}.ty'
    cmds.setAttr(tx_attr, 2)
    cmds.setAttr(ty_attr, 3)
    result = multiply_double_attributes(tx_attr, ty_attr)
    output_attr = result[0]
    assert cmds.getAttr(output_attr) == 6  # expected 2 * 3 = 6
