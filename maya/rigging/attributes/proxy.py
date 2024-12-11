from typing import List, Union

from pymel.core import Attribute
from pymel.core.nodetypes import Joint, Transform

from smks_core.logging import LOGGER, Indent
from smks_core.maya.nodes.attributes.connect import connect_attributes
from smks_core.maya.nodes.attributes.connections import (get_input_connections,
                                                         get_output_connections)
from smks_core.maya.nodes.attributes.duplicate import duplicate_attribute
from smks_core.maya.nodes.attributes.get.pymel import (
    get_pymel_attribute_instance)


from smks_core.maya.rigging.create.rig_elements import create_add_double_linear
from smks_core.maya.nodes.xforms.constants import PM_TRANSFORM_TYPES

REPORT_ATTRIBUTE_IGNORE_TYPES = ('TdataCompound',)


def add_proxy_attribute(original_item: List[Union[Transform,Joint]],
                        proxy_item: List[Union[Transform,Joint]],
                        attribute_name: str,
                        prefix: str=None,
                        force: bool=True,
                        lock: bool=False,
                        input: bool=False,
                        output: bool=True,
                        add: bool=False,
                        indent: int=0) -> Attribute:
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
        input: Connects all original_item's incoming connections into the
        proxy instead and then outputs it back from proxy to original.
        output: Connects all original_item's outgoing connections into the
        proxy first and then outputs it back into the original connection
        destinations.
        add: If the argument is True, an addDoubleLinear node will be
        created and connected before input/output connection (depending on the
        input/output arguments states).
        indent: logging indentation depth.

    Returns:
        New proxy attribute
    """
    if not isinstance(original_item, PM_TRANSFORM_TYPES):
        raise TypeError(f'Expected a source_item of type '
                        f'{PM_TRANSFORM_TYPES}, got {type(original_item)}.')
    if not isinstance(proxy_item, PM_TRANSFORM_TYPES):
        raise TypeError(f'Expected a destination_item of type '
                        f'{PM_TRANSFORM_TYPES}, got {type(proxy_item)}')
    if not isinstance(attribute_name, str):
        raise TypeError(f'Expected an attribute_name of type {str}, '
                        f'got {type(attribute_name)}')
    if prefix is None:
        prefix = ''

    ind = Indent(indent)
    LOGGER.debug(f'{ind.nt(1)}- {attribute_name}')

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


def add_proxy_attributes(source_item, destination_item, attrs, prefix='',
                         lock=False, force=1, input=False, output=True,
                         add=False, indent=0):
    """
    Add Proxy Attributes.

    - duplicate attribute onto dest item
    - Copy it's value
    - re-connecting it from the new dest attribute
    :param source_item: source item
    :type source_item: transform
    :param destination_item: destination item
    :type destination_item: transform
    :param attrs: list of attribute name
    :type attrs: list
    :param prefix: prefix name to add before the duplicated attribute name
    :type prefix: str
    :param force: Forces the connection. If the destination is already
    connected, the old connection is broken and the new one made.
    :type force: bool
    :param lock: If the argument is true, the destination attribute is locked
    after making the connection. If the argument is false, the connection is
    unlocked before making the connection.
    OLD ->
    specify the locked attribute behavior (-1 for ignore, 0 for raising
    errors when attributes are locked and 1 to force unlock and connection)
    :type lock: bool
    :param input:
    :type input:
    :param output:
    :type output:
    :param indent:
    :type indent:
    :return: new proxy attributes
    :rtype: list
    """
    if not isinstance(source_item, PM_TRANSFORM_TYPES):
        raise TypeError(f'Expected a source_item of type {PM_TRANSFORM_TYPES}, '
                        f'got {type(source_item)}')
    if not isinstance(destination_item, PM_TRANSFORM_TYPES):
        raise TypeError(f'Expected a destination_item of type '
                        f'{PM_TRANSFORM_TYPES}, got {type(destination_item)}')
    if not isinstance(attrs, (list, tuple)):
        raise TypeError(f'Expected a list of attrs, got {str} {type(attrs)}')

    ind = Indent(indent)
    LOGGER.debug(f'{ind.nt()}attrs ({attrs}): {len(attrs)}')
    LOGGER.debug(f'{ind.nt()}source_item: {source_item}')
    LOGGER.debug(f'{ind.nt()}destination_item: {destination_item}')
    proxy_attributes = []
    for attribute_name in attrs:
        proxy_attribute = add_proxy_attribute(source_item, destination_item,
                                              attribute_name, prefix=prefix,
                                              force=force, lock=lock,
                                              input=input, output=output,
                                              add=add, indent=1)
        proxy_attributes.append(proxy_attribute)
    plural = 's' * (len(proxy_attributes) > 1)
    LOGGER.info(f'Successfully added {len(proxy_attributes)} '
                f'proxy_attribute{plural}.')
    return proxy_attributes
