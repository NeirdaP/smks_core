"""Rigging Tools module."""
import logging
import pymel.core as pm
from smks_core.rigging import naming_conventions

SPACE = ' ' * 4


def set_attr(attribute, input):
    """
    Depending on the input arguments type, either set attribute to the given
    value, or connect it with the given input attribute.
    """
    single_value = ('double', 'float', 'doubleLinear')
    triple_value = ('double3', 'float3')

    logging.info('attribute: {}'.format(attribute))
    logging.info('input is of type {}'.format(type(input)))
    if type(input) is pm.general.Attribute:
        logging.info('{}Connecting it'.format(SPACE))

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
                raise TypeError(
                    'input type ({}) and attribute type ({}) do not match'
                    .format(in_type, at_type))

    elif type(input) in (float, int):
        if type(attribute) is pm.general.Attribute:
            at_type = attribute.type()
            if at_type in single_value:
                logging.info('{}Setting it at value: {}'.format(SPACE, input))
                logging.info('pm.setAttr({}, {})'.format(
                    attribute.name(), input))
                pm.setAttr(attribute, input)
            elif at_type in triple_value:
                sub_attr = attribute.children()[0]
                logging.info('{}Setting {} at value: {}'.format(
                    SPACE, sub_attr, input))
                logging.info(
                    'pm.setAttr({}, {})'.format(sub_attr.name(), input))
                pm.setAttr(sub_attr, input)

    elif type(input) in (list, tuple):
        logging.info('{}Looking for sub_type...'.format(SPACE))
        settable = True
        connectable = True
        for _ in input:
            if type(_) not in (float, int):
                settable = False
            if type(_) is not pm.general.Attribute:
                connectable = False
        logging.info('{}settable: {}'.format(SPACE * 2, settable))
        logging.info('{}connectable: {}'.format(SPACE * 2, connectable))

        if settable:
            pm.setAttr(attribute, input)
        if connectable:
            pm.connectAttr(input, attribute)

# def connect_mult(input1, input2, output, operation=1):
#     """
#     Create a multiplyDivide node,
#     If operation is set to 1 (Default), set to Multiply mode and connect given
#     arguments so that:
#         output = input1 * input 2

#     If operation is set to 2, set to Divide mode and connect given
#     arguments so that:
#         output = input1 / input 2

#     If operation is set to 3, set to Power mode and connect given
#     arguments so that:
#         output = input1 ^ input 2
#     """
#     name = '{}_mult'.format(output.split('.')[-1])
#     logging.info('Creating a multDoubleLinear node nammed {}'.format(name))
#     mult = pm.createNode('multDoubleLinear', n=name)

#     logging.info('pm.general.Attribute: {}'.format(pm.general.Attribute))
#     logging.info('type(input1): {}'.format(type(input1)))
#     logging.info('type(input2): {}'.format(type(input2)))
#     logging.info('type(output): {}'.format(type(output)))

#     set_attr(attribute=mult.input1, input=input1)
#     set_attr(attribute=mult.input2, input=input2)
#     set_attr(attribute=output, input=mult.output)


def connect_mult(input1, input2, output, operation=1, naming_convention=None):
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
    """
    if type(output) is not pm.general.Attribute:
        raise TypeError(
            'output ({}) should always be a Pymel.Attribute().'.format(
                type(output)))

    if not naming_convention:
        naming_convention = naming_conventions.NamingConvention()
    name = naming_convention.get_name(
        output.split('.')[-1], 'multiplyDivide', side=None)

    logging.info('Creating a multiplyDivide node nammed {}'.format(name))
    mult = pm.createNode('multiplyDivide', n=name)
    mult.operation.set(operation)

    logging.info('pm.general.Attribute: {}'.format(pm.general.Attribute))
    logging.info('type(input1): {}'.format(type(input1)))
    logging.info('type(input2): {}'.format(type(input2)))
    logging.info('type(output): {}'.format(type(output)))

    set_attr(attribute=mult.input1, input=input1)
    set_attr(attribute=mult.input2, input=input2)
    set_attr(attribute=output, input=mult.output)

# def parent(child, parent):
#     return pm.parent(child, parent)[0]
