"""Rigging Tools module."""
from smks_core.logging import LOGGER, SPACE
import pymel.core as pm
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION


def set_attr(attribute, input):
    """
    Depending on the input arguments type, either set attribute to the given
    value, or connect it with the given input attribute.
    """
    single_value = ('double', 'float', 'doubleLinear')
    triple_value = ('double3', 'float3')

    LOGGER.debug(f'attribute: {attribute}')
    LOGGER.debug(f'input is of type {type(input)}')
    if type(input) is pm.general.Attribute:
        LOGGER.debug(f'{SPACE}Connecting it')

        in_type = input.type()
        at_type = attribute.type()
        if in_type in single_value and at_type in single_value:
            pm.connectAttr(input, attribute)
        elif in_type in triple_value and at_type in triple_value:
            pm.connectAttr(input, attribute)
        else:
            if in_type in triple_value and at_type in single_value:
                pm.connectAttr(input.children()[0], attribute)
            elif at_type in triple_value and in_type in single_value:
                pm.connectAttr(input, attribute.children()[0])
            else:
                raise TypeError(f'input type ({in_type}) and attribute type '
                                f'({at_type}) do not match')

    elif type(input) in (float, int):
        if type(attribute) is pm.general.Attribute:
            at_type = attribute.type()
            if at_type in single_value:
                LOGGER.debug(f'{SPACE}Setting it at value: {input}')
                LOGGER.debug(f'pm.setAttr({attribute.name()}, {input})')
                pm.setAttr(attribute, input)
            elif at_type in triple_value:
                sub_attr = attribute.children()[0]
                LOGGER.debug(f'{SPACE}Setting {sub_attr} at value: {input}')
                LOGGER.debug(f'pm.setAttr({sub_attr.name()}, {input})')
                pm.setAttr(sub_attr, input)

    elif type(input) in (list, tuple):
        LOGGER.debug(f'{SPACE}Looking for sub_type...')
        settable = True
        connectable = True
        for _ in input:
            if type(_) not in (float, int):
                settable = False
            if type(_) is not pm.general.Attribute:
                connectable = False
        LOGGER.debug(f'{SPACE * 2}settable: {settable}')
        LOGGER.debug(f'{SPACE * 2}connectable: {connectable}')

        if settable:
            pm.setAttr(attribute, input)
        if connectable:
            pm.connectAttr(input, attribute)


def connect_mult(input1, input2, name, operation=1):
    """
    Create a multiplyDivide node,
    If operation is set to 1 (Default), set to Multiply mode and connect given
    arguments so that:
        output = input1 * input 2

    If operation is set to 2, set to Divide mode and connect given
    arguments so that:
        output = input1 / input 2

    If operation is set to 3, set to Power mode and connect given
    arguments so that:
        output = input1 ^ input 2
    :param input1:
    :type input1:
    :param input2:
    :type input2:
    :param name:
    :type name:
    :param operation:
    :type operation:
    :return:
    :rtype:
    """
    LOGGER.debug(f'Creating a multiplyDivide node named {name}')
    mult = pm.createNode('multiplyDivide', n=name)
    mult.operation.set(operation)

    LOGGER.debug(f'pm.general.Attribute: {pm.general.Attribute}')
    LOGGER.debug(f'type(input1): {type(input1)}')
    LOGGER.debug(f'type(input2): {type(input2)}')

    set_attr(attribute=mult.input1, input=input1)
    set_attr(attribute=mult.input2, input=input2)
    return mult.output

# def parent(child, parent):
#     return pm.parent(child, parent)[0]
