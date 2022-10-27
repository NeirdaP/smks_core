from smks_core.logging import LOGGER, Indent
from six import string_types
from smks_core.utils.maya.pymel_tools import get_pymel_attribute
from smks_core.utils.maya.attributes.duplicate import duplicate_attribute
from smks_core.utils.maya.attributes.connect import connect_attributes
from smks_core.utils.maya.xforms import PM_TRANSFORM_TYPES
from smks_core.utils.maya.attributes.connections import get_input_connections
from smks_core.utils.maya.attributes.connections import get_output_connections
from .. import create


REPORT_ATTRIBUTE_IGNORE_TYPES = ('TdataCompound',)


def add_proxy_attribute(
        original_item, proxy_item, attribute_name,
        prefix='', force=True, lock=False, input=False, output=True, add=False,
        indent=0
):
    """
    Add Proxy attribute named attribute_name from source_item into
    destination_item
    :param original_item: item carrying an attribute named attribute_name
    :type original_item: pm.nt.Transform, pm.nt.Joint
    :param proxy_item: item on which new proxy attribute should be added
    :type proxy_item: pm.nt.Transform, pm.nt.Joint
    :param attribute_name: name of the attribute to make a proxy for
    :type attribute_name: str
    :param prefix: text added before the proxy attribute name (to avoid
    attribute name clashes)
    :type prefix: str
    :param force: Forces the connection. If the destination is already
    connected, the old connection is broken and the new one made.
    :type force: bool
    :param lock: If the argument is true, the destination attribute is locked
    after making the connection. If the argument is false, the connection is
    unlocked before making the connection.
    :type lock: bool
    :param input: Connects all original_item's incoming connections into the
    proxy instead and then outputs it back from proxy to original
    :type input: bool
    :param output: Connects all original_item's outgoing connections into the
    proxy first and then outputs it back into the original connection
    destinations
    :type output: bool
    :param add: If the argument is True, an addDoubleLinear node will be
    created and connected before input/output connection (depending on the
    input/output arguments states)
    :type add: bool
    :param indent: logging indentation depth
    :type indent: int
    :return: New proxy attribute
    :rtype: pm.Attribute
    """

    if not isinstance(original_item, PM_TRANSFORM_TYPES):
        raise TypeError('Expected a source_item of type {}, got {}'.format(
            PM_TRANSFORM_TYPES, type(original_item)))
    if not isinstance(proxy_item, PM_TRANSFORM_TYPES):
        raise TypeError('Expected a destination_item of type {}, got {}'.format(
            PM_TRANSFORM_TYPES, type(proxy_item)))
    if not isinstance(attribute_name, string_types):
        raise TypeError('Expected an attribute_name of type {}, '
                        'got {}'.format(string_types, type(attribute_name)))

    ind = Indent(indent)
    LOGGER.debug('{}- {}'.format(ind.nt(1), attribute_name))

    original_attribute = get_pymel_attribute(original_item, attribute_name)

    if original_attribute.type() in REPORT_ATTRIBUTE_IGNORE_TYPES:
        LOGGER.warning(
            'source_attr {} will be ignored because it\'s type is in {}.'
            .format(original_attribute, REPORT_ATTRIBUTE_IGNORE_TYPES))
        pass

    proxy_attribute = duplicate_attribute(
        original_attribute, proxy_item, prefix=prefix)

    if input and output:
        raise RuntimeError('Expected either input or output, got both.')

    kwargs = {'force': force, 'lock': lock}
    if input:
        LOGGER.info('input mode')
        # get input_connections
        input_connections = get_input_connections(original_attribute)
        LOGGER.info(
            'Found {} input_connections from original_attribute {}'.format(
                len(input_connections), original_attribute))
        if len(input_connections) > 1:
            raise IndexError(
                'Expected a single input connection for attribute {}, got {}'
                .format(original_attribute, len(input_connections)))
        input_connection = input_connections[0]

        if add:
            # if add mode is active, create an addDoubleLinear node and plug
            # existing input connection as input1 and new proxy attribute as
            # input 2, then plug output attribute (the sum result) back into
            # original_attribute (input + proxy > original)
            proxy_adl = create.add_double_linear('{}_proxy'.format(
                attribute_name))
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
        LOGGER.info(
            'Found {} output_connections from original_attribute {}'.format(
                len(output_connections), original_attribute))

        if add:
            proxy_adl = create.add_double_linear('{}_proxy'.format(
                attribute_name))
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


def add_proxy_attributes(
        source_item,
        destination_item,
        attrs,
        prefix='',
        lock=False,
        force=1,
        input=False,
        output=True,
        add=False,
        indent=0
):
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
        raise TypeError('Expected a source_item of type {}, got {}'.format(
            PM_TRANSFORM_TYPES, type(source_item)))
    if not isinstance(destination_item, PM_TRANSFORM_TYPES):
        raise TypeError('Expected a destination_item of type {}, got {}'.format(
            PM_TRANSFORM_TYPES, type(destination_item)))
    if not isinstance(attrs, (list, tuple)):
        raise TypeError('Expected a list of attrs, got {}'.format(
            string_types, type(attrs)))

    ind = Indent(indent)
    LOGGER.debug('{}attrs ({}): {}'.format(ind.nt(), attrs, len(attrs)))
    LOGGER.debug('{}source_item: {}'.format(ind.nt(), source_item))
    LOGGER.debug('{}destination_item: {}'.format(ind.nt(), destination_item))
    proxy_attributes = []
    for attribute_name in attrs:
        proxy_attribute = add_proxy_attribute(
            source_item,
            destination_item,
            attribute_name,
            prefix=prefix,
            force=force,
            lock=lock,
            input=input,
            output=output,
            add=add,
            indent=1
        )
        proxy_attributes.append(proxy_attribute)
    LOGGER.info(
        'Successfully added {} proxy_attribute{}.'.format(
            len(proxy_attributes), 's' * (len(proxy_attributes) > 1)
        )
    )
    return proxy_attributes
