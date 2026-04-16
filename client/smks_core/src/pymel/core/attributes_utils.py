from __future__ import annotations

from typing import Any

# Pymel
from pymel import core as pm
from pymel.core import Attribute, PyNode
from pymel.core.nodetypes import Transform, Joint


# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER, SPACE, get_, Indent
from smks_core.src.smks_utils.python import check_type

# Core - Maya
from smks_core.src.maya.core.nodes.dg.operation_nodes import (
    create_add_double_linear)
from smks_core.src.maya.core.nodes.dg import MayaDgType
from smks_core.src.maya.core.nodes.attributes.validator_utils import (
    check_kwargs, is_connectable_attribute as _is_connectable_attribute)
from smks_core.src.maya.core.nodes.attributes.enums import MayaAttrArg

# Local
from .nodes.attributes.utils import (add_kwarg_attribute, connect_attributes,
                                     get_add_attr_arg_setting,
                                     get_input_connections,
                                     get_output_connections)
from .nodes.attributes import get_pymel_attribute_instance
from .nodes.attributes.constants import REPORT_ATTRIBUTE_IGNORE_TYPES
from .nodes.dag.xforms import PM_TRANSFORM_TYPES


def set_attr(attribute, input: Attribute | float | int):
    """
    Depending on the input arguments type, either set attribute to the given
    value, or connect it with the given input attribute.
    """
    single_value = ('double', 'float', 'doubleLinear')
    triple_value = ('double3', 'float3')

    LOGGER.debug(f'attribute: {attribute}')
    LOGGER.debug(f'input is of type {type(input)}')
    if type(input) is Attribute:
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
        if type(attribute) is Attribute:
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
            if type(_) is not Attribute:
                connectable = False
        LOGGER.debug(f'{SPACE * 2}settable: {settable}')
        LOGGER.debug(f'{SPACE * 2}connectable: {connectable}')

        if settable:
            pm.setAttr(attribute, input)
        if connectable:
            pm.connectAttr(input, attribute)


def duplicate_attribute(source_attribute: Attribute,
                        destination_item: Transform,
                        prefix: str=None,
                        kwargs_override: dict=None):
    """
    Duplicate source attribute to destination item with same type, value and
    parameters
    Args:
        source_attribute: source attribute
        destination_item: destination item
        prefix: can be used to any text before attribute's name
        kwargs_override: optional dict to override certain keyword arguments.

    Returns:
        New duplicate attribute on destination item
    """
    if prefix is None:
        prefix = ''

    if kwargs_override is None:
        kwargs_override = dict()
    check_type(prefix, str, 'prefix')

    if not destination_item or not pm.objExists(destination_item):
        raise ValueError(f"Expected a destination_item transform, "
                         f"got: {destination_item} of type: "
                         f"{type(destination_item)}")

    # Get info from source_attribute

    kwargs = get_attr_kwargs(source_attribute, prefix=prefix)
    source_attr_value = source_attribute.get()
    if source_attr_value is None and source_attribute.type() == 'string':
        source_attr_value = ''
    if kwargs_override:
        kwargs.update(kwargs_override)
        for hasLimit, limit in (('hasMinValue', 'minValue'),
                                ('hasMaxValue', 'maxValue')):
            if hasLimit in kwargs_override.keys():
                if kwargs_override.get(hasLimit) is False:
                    kwargs.pop(limit, None)

    # Create identical duplicated_attribute from kwargs and set its value
    duplicated_attribute = add_kwarg_attribute(destination_item, **kwargs)
    if not kwargs_override:
        check_duplicate_attribute(source_attribute, duplicated_attribute)

    duplicated_attribute.set(source_attr_value)

    # set duplicated_Attribute's lock state according to source_attributes's
    if source_attribute.get(lock=True):
        duplicated_attribute.set(lock=True)

    # Disabled because not always relevant.
    # check_dvs_are_identical(source_attribute, duplicated_attribute)

    return duplicated_attribute


def get_attr_kwargs(attr: Attribute, prefix: str=None) -> dict[str, Any]:
    """
    Return the keyword arguments (kwargs) that allow to replicate given Maya
    attribute.
    Args:
        attr: original pymel attribute instance.
        prefix: optional prefix string.

    Returns:
        dict of keyword arguments dict to be used as **kwargs with Maya addAttr

    Raises:
        TypeError: if attr is not of type Attribute.
        ValueError: if both attributeType and dataType have been identified.

    """
    check_type(attr, Attribute, 'attr')
    kwargs = {}
    arg_settings = [MayaAttrArg.LN, MayaAttrArg.NN, MayaAttrArg.AT,
                    MayaAttrArg.DT, MayaAttrArg.EN, MayaAttrArg.KEYABLE,
                    MayaAttrArg.HAS_MIN_VALUE, MayaAttrArg.MIN_VALUE,
                    MayaAttrArg.HAS_MAX_VALUE, MayaAttrArg.MAX_VALUE,
                    MayaAttrArg.DV, MayaAttrArg.PARENT]
    for attr_arg in arg_settings:
        value = get_add_attr_arg_setting(attr, attr_arg, prefix=prefix)
        if value is not None:
            kwargs[str(attr_arg.value)] = value
    check_kwargs(kwargs)
    return kwargs


def add_proxy_attribute(
        original_item: list[Transform | Joint],
        proxy_item: list[Transform | Joint],
        attribute_name: str,
        prefix: str=None,
        force: bool=True,
        lock: bool=False,
        _input: bool=False,
        output: bool=True,
        add: bool=False) -> Attribute:
    """
    Add a Proxy attribute named attribute_name from source_item into
    destination_item.
    Args:
        original_item: item carrying an attribute named attribute_name
        proxy_item: item on which new proxy attribute should be added
        attribute_name: name of the attribute to make a proxy for
        prefix: text added before the proxy attribute name (to
        avoid attribute name clashes).
        force: Forces the connection. If the destination is already
        connected, the old connection is broken and the new one made.
        lock: If the argument is true, the destination attribute is locked
        after making the connection. If the argument is false, the connection
        is unlocked before making the connection.
        _input: Connects all original_item's incoming connections into the
        proxy instead and then outputs it back from proxy to original.
        output: Connects all original_item's outgoing connections into the
        proxy first and then outputs it back into the original connection
        destinations.
        add: If the argument is True, an addDoubleLinear node will be
        created and connected before input/output connection (depending on the
        input/output arguments states).

    Returns:
        New proxy attribute
    """
    check_type(original_item, PM_TRANSFORM_TYPES, 'original_item')
    check_type(proxy_item, PM_TRANSFORM_TYPES, 'proxy_item')
    check_type(attribute_name, str, 'attribute_name')

    LOGGER.debug(f'{get_(1)}- {attribute_name}')

    original_attribute = get_pymel_attribute_instance(original_item,
                                                      attribute_name)

    if original_attribute.type() in REPORT_ATTRIBUTE_IGNORE_TYPES:
        LOGGER.warning(f'source_attr {original_attribute} will be ignored '
                       f'because it\'s type is in '
                       f'{REPORT_ATTRIBUTE_IGNORE_TYPES}.')
        pass

    proxy_attribute = duplicate_attribute(original_attribute, proxy_item,
                                          prefix=prefix)

    if input and output:
        raise RuntimeError('Expected either input or output, got both.')

    kwargs = {'force': force, 'lock': lock}
    if input:
        LOGGER.info('input mode')
        # get input_connections
        input_connections = get_input_connections(original_attribute)
        LOGGER.info(f'Found {len(input_connections)} input_connections from '
                    f'original_attribute {original_attribute}')
        if len(input_connections) > 1:
            raise IndexError(f'Expected a single input connection for '
                             f'attribute {original_attribute}, got '
                             f'{len(input_connections)}.')
        input_connection = input_connections[0]

        if add:
            # if add mode is active, create an addDoubleLinear node and plug
            # existing input connection as input1 and new proxy attribute as
            # input 2, then plug output attribute (the sum result) back into
            # original_attribute (input + proxy > original)
            proxy_adl = create_add_double_linear(f'{attribute_name}_proxy')
            connect_attributes(input_connection, proxy_adl.input1, **kwargs)
            connect_attributes(proxy_attribute, proxy_adl.input2, **kwargs)
            connect_attributes(proxy_adl.output, original_attribute)
        else:
            # by default, connect the input connection into the new
            # proxy_attribute, then connect the proxy_attribute back into the
            # original_attribute (input > proxy > original)
            connect_attributes(input_connection, proxy_attribute, **kwargs)
            connect_attributes(proxy_attribute, original_attribute, **kwargs)
    elif output:
        LOGGER.info('output mode')
        # get output_connections
        output_connections = get_output_connections(original_attribute)
        LOGGER.info(f'Found {len(output_connections)} output_connections from '
                    f'original_attribute {original_attribute}')

        if add:
            proxy_adl = create_add_double_linear(f'{attribute_name}_proxy')
            connect_attributes(original_attribute, proxy_adl.input1, **kwargs)
            connect_attributes(proxy_attribute, proxy_adl.input2, **kwargs)
            final_proxy_attribute = proxy_adl.output
        else:
            final_proxy_attribute = proxy_attribute
            connect_attributes(original_attribute, proxy_attribute, **kwargs)
        for connection in output_connections:
            connect_attributes(final_proxy_attribute, connection, **kwargs)

    # Make new duplicated attribute appear on the channel box as keyable
    # and unlocked
    proxy_attribute.set(lock=False, channelBox=True)
    proxy_attribute.set(keyable=True)

    return proxy_attribute


def add_proxy_attributes(source_item: Transform | Joint,
                         destination_item: Transform | Joint,
                         attrs: list[str],
                         prefix: str=None,
                         lock: bool=False,
                         force: bool=1,
                         _input: bool=False,
                         output=True,
                         add: bool=False,
                         indent=0):
    """
    Add Proxy Attributes.

    - duplicate attribute onto dest item
    - Copy its value
    - re-connecting it from the new dest attribute
    Args:
        source_item:
        destination_item:
        attrs: list of attribute name
        prefix: prefix name to add before the duplicated attribute name
        lock: If the argument is true, the destination attribute is locked
        after making the connection. If the argument is false, the connection
        is unlocked before making the connection.
        force: Forces the connection. If the destination is already
        connected, the old connection is broken and the new one made.
        OLD ->
        specify the locked attribute behavior (-1 for ignore, 0 for raising
        errors when attributes are locked and 1 to force unlock and connection)
        _input:
        output:
        add:
        indent:

    Returns:
        new proxy attributes
    """
    if not isinstance(source_item, PM_TRANSFORM_TYPES):
        raise TypeError(f'Expected a source_item of type {PM_TRANSFORM_TYPES}'
                        f', got {type(source_item)}')
    if not isinstance(destination_item, PM_TRANSFORM_TYPES):
        raise TypeError(f'Expected a destination_item of type '
                        f'{PM_TRANSFORM_TYPES}, got {type(destination_item)}')
    if not isinstance(attrs, (list, tuple)):
        raise TypeError(f'Expected a list of attrs, got {str} {type(attrs)}')

    LOGGER.debug(f'{get_(0)}attrs ({attrs}): {len(attrs)}')
    LOGGER.debug(f'{get_(0)}source_item: {source_item}')
    LOGGER.debug(f'{get_(0)}destination_item: {destination_item}')
    proxy_attributes = []
    for attribute_name in attrs:
        proxy_attribute = add_proxy_attribute(source_item, destination_item,
                                              attribute_name, prefix=prefix,
                                              force=force, lock=lock,
                                              _input=_input, output=output,
                                              add=add)
        proxy_attributes.append(proxy_attribute)
    plural = 's' * (len(proxy_attributes) > 1)
    LOGGER.info(f'Successfully added {len(proxy_attributes)} '
                f'proxy_attribute{plural}.')
    return proxy_attributes


def report_attribute(new_leader_node: PyNode,
                     original_attribute_holder_node: PyNode,
                     attribute_name: str, prefix: str=None,
                     force_locked: int=-1, indent: int=0) -> Attribute:
    """
    Report attribute named attribute_name from source_item onto
    destination_item
    Args:
        new_leader_node: on which new attribute should be added.
        original_attribute_holder_node: item that already holds the original
        attribute.
        attribute_name:
        prefix:
        force_locked:
        indent: logging indentation depth

    Returns:

    """
    check_type(attribute_name, str)

    if prefix is None:
        prefix = ''

    ind = Indent(indent)
    LOGGER.debug(f'{ind.nt(1)}- {attribute_name}')

    original_attribute = get_pymel_attribute_instance(
            original_attribute_holder_node, attribute_name)

    if original_attribute.type() in REPORT_ATTRIBUTE_IGNORE_TYPES:
        LOGGER.warning(f'source_attr {original_attribute} will be ignored '
                       f'because it\'s type is in '
                       f'{REPORT_ATTRIBUTE_IGNORE_TYPES}.')
        pass

    duplicated_attribute = duplicate_attribute(original_attribute,
                                               new_leader_node,
                                               prefix=prefix)

    connect_attributes(duplicated_attribute, original_attribute, force=True,
                       lock=False)

    # Make new duplicated attribute appear on the channel box as keyable
    # and unlocked
    duplicated_attribute.set(lock=False, channelBox=True)
    duplicated_attribute.set(keyable=True)
    return duplicated_attribute


def report_attributes(source_node: PyNode, destination_node: PyNode,
                      attrs: list[str], prefix=None, force_locked: int=-1):
    """
    Report Attribute.
    - duplicate attribute onto dest item
    - Copy its value
    - re-connecting it from the new dest attribute
    Args:
        source_node: source item
        destination_node: destination item
        attrs: list of attribute name
        prefix: prefix name to add before the duplicated attribute name
        force_locked: specify the locked attribute behavior (-1 for ignore,
        0 for raising errors when attributes are locked and 1 to force
        unlock and connection).

    Returns:
        List of new attributes
    """
    check_type(attrs, (list, tuple))
    return [report_attribute(source_node, destination_node, attr_name,
                             prefix=prefix, force_locked=force_locked,
                             indent=1) for attr_name in attrs]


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
    Args:
        input1:
        input2:
        name:
        operation:

    Returns:

    """
    mult = pm.createNode(MayaDgType.MULTIPLY_DIVIDE.value, n=name)
    mult.operation.set(operation)
    set_attr(attribute=mult.input1, input=input1)
    set_attr(attribute=mult.input2, input=input2)
    return mult.output


def check_duplicate_attribute(source_attribute, duplicated_attribute):
    # Check src and new leader minValue
    src_min_value = pm.addAttr(source_attribute, q=True, minValue=True)
    min_value = pm.addAttr(duplicated_attribute, q=True, minValue=True)
    LOGGER.debug(f'source_attr.get(minValue=True): {src_min_value}')
    LOGGER.debug(f'new_leader_attr.get(minValue=True): {min_value}')
    if src_min_value != min_value:
        raise ValueError(f'source_attr and new_leader_attr have different '
                         f'min_values ({src_min_value}, {min_value})')

    source_attribute_type = source_attribute.type()
    duplicated_attribute_type = duplicated_attribute.type()

    if duplicated_attribute_type != source_attribute_type:
        raise TypeError(f'Expected type {source_attribute_type} for '
                        f'duplicated_attribute {duplicated_attribute}, got '
                        f'{duplicated_attribute_type}.')


def check_dvs_are_identical(attr_a: Attribute, attr_b: Attribute):
    """
    Check that both user defined attributes have the same default value.
    Args:
        attr_a:
        attr_b:

    Raises:
        ValueError: if attr_a and attr_b do not have the same default value.
    """
    dv_a = pm.addAttr(attr_a, q=True, dv=True)
    dv_b = pm.addAttr(attr_b, q=True, dv=True)
    if dv_a and dv_b and not dv_a == dv_b:
        raise ValueError(f'Expected same dv for attr_a {attr_a} and attr_b '
                         f'{attr_b}, got: {dv_a}, {dv_b}.')


def is_connectable_attribute(attribute: str | Attribute) -> bool:
    """
    Return True if given attribute has no incoming_connection and False
    otherwise.
    """
    return _is_connectable_attribute(str(attribute))
