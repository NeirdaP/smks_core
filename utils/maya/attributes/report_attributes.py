from smks_core.logging import LOGGER, Indent
import pymel.core as pm
from .attr_kwargs import get_attr_kwargs
from .attr_kwargs import update_kwargs_for_explicit_long_name
from .attr_kwargs import add_kwarg_attribute


def report_attributes(
        src_item, attrs, dest_item, custom_name='', explicit_long_name=True,
        indent=0, force_locked=-1):
    """
    Report Attribute.

    - duplicate attribute onto dest item
    - Copy it's value
    - re-connecting it from the new dest attribute
    :param src_item: source item
    :type src_item: transform
    :param attrs: list of attribute name
    :type attrs: list
    :param dest_item: destination item
    :type dest_item: transform
    :param custom_name:
    :type custom_name:
    :param explicit_long_name: if True, add source_item name as a prefix of
    the new attribute name
    :type explicit_long_name: True
    :param indent:
    :type indent:
    :param force_locked: specify the locked attribute behavior (-1 for
    ignore, 0 for raising errors when attributes are locked and 1 to force
    unlock and connection)
    :type force_locked: int
    """
    ind = Indent(indent)
    import logging
    LOGGER.setLevel(logging.DEBUG)
    LOGGER.debug('{}attrs: {}'.format(ind.nt(), attrs))
    # pymel_attrs = [pm.Attribute(attr) for attr in attrs]
    # LOGGER.debug('{}pymel_attrs: {}'.format(ind.nt(), pymel_attrs))
    LOGGER.debug('{}src_item: {}'.format(ind.nt(), src_item))
    LOGGER.debug('{}dest_item: {}'.format(ind.nt(), dest_item))
    for source_attr in attrs:
        LOGGER.debug('{}- {}'.format(ind.nt(1), source_attr))
        if not isinstance(source_attr, pm.Attribute):
            source_attr = pm.Attribute(str(src_item) + '.' + str(source_attr))

        LOGGER.debug('{}source_attr: {} ({})'.format(
            ind.nt(2), source_attr, source_attr.type()))
        if source_attr.type() not in ('TdataCompound',):
            kwargs = get_attr_kwargs(source_attr)

            if explicit_long_name:
                LOGGER.debug(
                    '{}explicit_long_name is {}, using source_item name in the'
                    ' new attribute name...'.format(
                        ind.nt(1), explicit_long_name))
                kwargs = update_kwargs_for_explicit_long_name(
                    kwargs, source_attr.node().shortName(stripNamespace=True))

            new_leader_attr = add_kwarg_attribute(dest_item, **kwargs)
            # new_leader_attr = add_attr(attr_type=)
            if source_attr.get(lock=True):
                new_leader_attr.set(lock=True)
            else:
                source_attr_value = source_attr.get()

                # Check src and new leader minValue
                src_min_value = pm.addAttr(source_attr, q=True, minValue=True)
                min_value = pm.addAttr(new_leader_attr, q=True, minValue=True)
                LOGGER.debug('source_attr_value: {}'.format(source_attr_value))
                LOGGER.debug('source_attr.get(minValue=True): {}'.format(
                    src_min_value))
                LOGGER.debug('new_leader_attr.get(minValue=True): {}'.format(
                    min_value))
                if src_min_value != min_value:
                    raise ValueError('source_attr and new_leader_attr have '
                                     'different min_values ({}, {})'.format(
                                        src_min_value, min_value))

                new_leader_attr.set(source_attr_value)

            try:
                pm.connectAttr(new_leader_attr, source_attr)
            except Exception as e:
                if force_locked == -1:
                    continue
                elif force_locked == 1:
                    pm.connectAttr(new_leader_attr, source_attr, f=True)
                else:
                    raise e
            new_leader_attr.set(lock=False, channelBox=True)
            new_leader_attr.set(keyable=True)
    LOGGER.setLevel(logging.INFO)