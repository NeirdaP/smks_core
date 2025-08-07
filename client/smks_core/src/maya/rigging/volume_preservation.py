import pymel.core as pm
from maya import cmds

from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)

from smks_core.src.maya.naming_conventions.maya_naming_convention import (
    MayaNamingConvention)
from smks_core.src.maya.nodes.builder import create_node
from smks_core.src.maya.nodes.dg.dg_create import dg_node
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.python.object_types import check_type


def get_stretch_ratio_attr(
        input_attr: pm.Attribute, base_name, global_scale_attr=None,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION):
    """
    Return an attribute that reflects the stretchiness or squashiness of the
    given input_attr, based on its original value (considered its rest value).
    Optionally, the rest value can be multiplied by a global_scale_attr.
    output = input_attr_dynamic_value / input_attr_rest_value (* global_scale_attr)
    """
    if not base_name:
        base_name = f'{input_attr}_volume_preservation'

    # Mass Compensation Ratio Multiply Divide
    item_type = MayaDgType.MULTIPLY_DIVIDE
    name = naming_convention.get_name(f'{base_name}_volume_preservation',
                                      item_type)
    mass_comp_ratio_md = pm.createNode(item_type, name=name)
    mass_comp_ratio_md.operation.set(2)
    pm.connectAttr(input_attr, mass_comp_ratio_md.input1X)
    if global_scale_attr:
        item_type = MayaDgType.MULT_DOUBLE_LINEAR
        core_name = f'{base_name}_global_scale'
        name = naming_convention.get_name(core_name, item_type)
        glob_scale_mdl = pm.createNode(item_type, n=name)
        glob_scale_mdl.input1.set(input_attr.get())
        pm.connectAttr(global_scale_attr, glob_scale_mdl.input2)

        pm.connectAttr(glob_scale_mdl.output, mass_comp_ratio_md.input2X)
    else:
        mass_comp_ratio_md.input2X.set(input_attr.get())

    return mass_comp_ratio_md.outputX


def add_volume_preservation(
        stretch_ratio_attr: str, core_name, side,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION) -> str:
    """
    Return an attribute that allows mass conservation when used in combination
    with input stretch_ratio_attr
    output = 1/input^0.5
    Args:
        stretch_ratio_attr: 
        core_name: 
        side: 
        naming_convention: 

    Returns:
        New attribute

    """
    check_type(stretch_ratio_attr, str, 'stretch_ratio_attr')
    inv_sqrt_md = create_node(MayaDgType.MULTIPLY_DIVIDE, core_name=core_name,
                              side=side, extra_part='inv_sqrt',
                              naming_convention=naming_convention)
    # inv_sqrt_md.operation.set(3)
    # inv_sqrt_md.input2X.set(-0.5)
    cmds.setAttr(f'{inv_sqrt_md}.operation', 3)
    cmds.setAttr(f'{inv_sqrt_md}.input2X', -0.5)
    cmds.connectAttr(stretch_ratio_attr, f'{inv_sqrt_md}.input1X')

    return f'{inv_sqrt_md}.outputX'
