import pymel.core as pm

from smks_core.maya.naming_conventions.constants import DEFAULT_NAMING_CONVENTION
from smks_core.maya.nodes.enums import MayaNodeType


def get_stretch_ratio_attr(input_attr, base_name, global_scale_attr=None,
                           naming_convention=DEFAULT_NAMING_CONVENTION):
    """
    Return an attribute that reflects the stretchiness or squashiness of the
    given input_attr, based on its original value (considered its rest value).
    Optionally, the rest value can be multiplied by a global_scale_attr.
    output = input_attr_dynamic_value / input_attr_rest_value (* global_scale_attr)
    """
    if not base_name:
        base_name = '{}_mass_compensation'.format(input_attr)

    # Mass Compensation Ratio Multiply Divide
    mass_comp_ratio_md = pm.createNode(
        'multiplyDivide', name=naming_convention.get_name(
            '{}_mass_comp'.format(base_name), 'multiplyDivide'))
    mass_comp_ratio_md.operation.set(2)
    pm.connectAttr(input_attr, mass_comp_ratio_md.input1X)
    if global_scale_attr:
        glob_scale_mdl = pm.createNode(
            'multDoubleLinear',
            n=naming_convention.get_name(
                '{}_global_scale'.format(base_name), 'multDoubleLinear'))
        glob_scale_mdl.input1.set(input_attr.get())
        pm.connectAttr(global_scale_attr, glob_scale_mdl.input2)

        pm.connectAttr(glob_scale_mdl.output, mass_comp_ratio_md.input2X)
    else:
        mass_comp_ratio_md.input2X.set(input_attr.get())

    return mass_comp_ratio_md.outputX


def add_mass_conservation(stretch_ratio_attr, core_name, side,
                          naming_convention=DEFAULT_NAMING_CONVENTION):
    """
    Return an attribute that allows mass conservation when used in combination
    with input stretch_ratio_attr
    output = 1/input^0.5
    :param stretch_ratio_attr:
    :type stretch_ratio_attr:
    :param base_name:
    :type base_name:
    :param naming_convention:
    :type naming_convention:
    :return:
    :rtype:
    """
    name = naming_convention.get_name(core_name=core_name, side=side,
                                      item_type=MayaNodeType.MULTIPLY_DIVIDE,
                                      extra_part='inv_sqrt')
    inv_sqrt_md = pm.createNode(MayaNodeType.MULTIPLY_DIVIDE,
                                name=name)
    inv_sqrt_md.operation.set(3)
    inv_sqrt_md.input2X.set(-0.5)
    pm.connectAttr(stretch_ratio_attr, inv_sqrt_md.input1X)

    return inv_sqrt_md.outputX
