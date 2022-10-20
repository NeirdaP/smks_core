from smks_core.logging import LOGGER, Indent
from six import string_types
from ..pymel_tools import get_pymel_attribute
from .duplicate import duplicate_attribute
from .connect import connect_attributes
from ..xforms import PM_TRANSFORM_TYPES
from .connections import get_input_connections
from .connections import get_output_connections


REPORT_ATTRIBUTE_IGNORE_TYPES = ('TdataCompound',)


def add_proxy_attribute(
        source_item, destination_item, attribute_name,
        prefix='', force=True, lock=False, input=False, output=True, indent=0
):
    """
    Add Proxy attribute named attribute_name from source_item into
    destination_item
    :param source_item: item carrying an attribute named attribute_name
    :type source_item: pm.nt.Transform, pm.nt.Joint
    :param destination_item: item on which new attribute should be added
    :type destination_item: pm.nt.Transform, pm.nt.Joint
    :param attribute_name:
    :type attribute_name: str
    :param prefix:
    :type prefix: str
    :param force: Forces the connection. If the destination is already
    connected, the old connection is broken and the new one made.
    :type force: bool
    :param lock: If the argument is true, the destination attribute is locked
    after making the connection. If the argument is false, the connection is
    unlocked before making the connection.
    :type lock: bool
    :param input:
    :type input:
    :param output:
    :type output:
    :param indent: logging indentation depth
    :type indent: int
    :return:
    :rtype:
    """

    if not isinstance(source_item, PM_TRANSFORM_TYPES):
        raise TypeError('Expected a source_item of type {}, got {}'.format(
            PM_TRANSFORM_TYPES, type(source_item)))
    if not isinstance(destination_item, PM_TRANSFORM_TYPES):
        raise TypeError('Expected a destination_item of type {}, got {}'.format(
            PM_TRANSFORM_TYPES, type(destination_item)))
    if not isinstance(attribute_name, string_types):
        raise TypeError('Expected an attribute_name of type {}, '
                        'got {}'.format(string_types, type(attribute_name)))

    ind = Indent(indent)
    LOGGER.debug('{}- {}'.format(ind.nt(1), attribute_name))

    original_attribute = get_pymel_attribute(source_item, attribute_name)

    if original_attribute.type() in REPORT_ATTRIBUTE_IGNORE_TYPES:
        LOGGER.warning(
            'source_attr {} will be ignored because it\'s type is in {}.'
            .format(original_attribute, REPORT_ATTRIBUTE_IGNORE_TYPES))
        pass

    proxy_attribute = duplicate_attribute(
        original_attribute, destination_item, prefix=prefix)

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
        for connection in input_connections:
            connect_attributes(connection, proxy_attribute, **kwargs)
            connect_attributes(proxy_attribute, original_attribute, **kwargs)
    elif output:
        LOGGER.info('output mode')
        # get output_connections
        output_connections = get_output_connections(original_attribute)
        LOGGER.info(
            'Found {} output_connections from original_attribute {}'.format(
                len(output_connections), original_attribute))
        for connection in output_connections:
            connect_attributes(proxy_attribute, connection, **kwargs)
        # Connect attributes
        connect_attributes(original_attribute, proxy_attribute, **kwargs)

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
            indent=1
        )
        proxy_attributes.append(proxy_attribute)
    LOGGER.info(
        'Successfully added {} proxy_attribute{}.'.format(
            len(proxy_attributes), 's' * (len(proxy_attributes) > 1)
        )
    )
    return proxy_attributes
