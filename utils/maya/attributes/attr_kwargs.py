from smks_core.logging import LOGGER, Indent, SPACE
import pymel.core as pm
import maya.cmds as mc
import pprint

from smks_core.utils.maya.exceptions import AttributeNameError

FORBIDDEN_ATTRIBUTE_TYPES = ('Tdata', 'typed', )
FORBIDDEN_DATA_TYPES = ('TdataNumeric', 'double2')


def get_attr_kwargs(attr, prefix=''):
    """
    Return keyword arguments (kwargs) that allow to replicate given
    Maya attribute
    :param attr: original attribute
    :type attr: pm.Attribute
    :param prefix: prefix to add before the attribute name
    :type prefix: str
    :return: keyword arguments dict to be used as **kwargs with Maya addAttr
    :rtype: dict
    """
    if not isinstance(attr, pm.Attribute):
        raise TypeError('Expected a Pymel attribute ({}), got: {}'.format(
            pm.Attribute, type(attr)))

    ind = Indent(0)
    kwargs = {}
    for _ in (
            'ln', 'nn', 'at', 'dt', 'en', 'keyable',
            'hasMinValue', 'minValue',
            'hasMaxValue', 'maxValue',
            'dv', 'parent'):
        LOGGER.debug('{}- {}'.format(ind.nt(1), _))

        query_args = {_: True}
        LOGGER.debug('{}query_args: {}'.format(ind.nt(2), query_args))

        # if _ == 'dt':
        #     kwargs_at_value = kwargs.get('at')
        #     LOGGER.info('kwargs_at_value: {}'.format(kwargs_at_value))
        #     if kwargs_at_value:
        #         LOGGER.info('attribute type has already been queried!')
        #         if kwargs_at_value in FORBIDDEN_ATTRIBUTE_TYPES:
        #             raise ValueError('FORBIDDEN_ATTRIBUTE_TYPES {} '
        #                              'detected'.format(kwargs_at_value))
        #         else:
        #             raise RuntimeError(
        #                 'Unexpected kwargs_at_value: {}'.format(
        #                     kwargs_at_value))

        try:
            LOGGER.debug(
                '{}pm.attributeQuery(\'{}\', n=\'{}\', **{})'.format(
                    ind.nt(3), attr.attrName(), attr.node(), query_args))

            value = pm.attributeQuery(
                attr.attrName(), n=attr.node(), **query_args)

            LOGGER.debug('{}value: {}'.format(ind.nt(4), value))
        except TypeError as e:
            LOGGER.warning(str(e))
            LOGGER.warning(
                "Unable to query initial value for {}, through "
                "attributeQuery, using addAttr(q=True) instead".format(_))
            # value = ' '
            query_args['query'] = True
            LOGGER.debug(
                '{}pm.addAttr(\'{}\', **{})'.format(ind.nt(4), str(attr),
                                                    query_args))
            # Use maya.cmds instead of pymel because of error raising in pm
            try:
                value = pm.addAttr(str(attr), **query_args)
            except TypeError as e2:
                value = mc.addAttr(str(attr), **query_args)

        # value overrides
        if _ == 'parent':
            LOGGER.debug('value: {} ({})'.format(value, type(value)))
            LOGGER.debug('attr: {} ({})'.format(attr, type(attr)))
            value_name = value.attrName(includeNode=True)
            attr_name = attr.attrName(includeNode=True)
            LOGGER.debug('value_name: {}'.format(value_name))
            LOGGER.debug('attr_name: {}'.format(attr_name))
            value = None
        elif _ in ('ln', 'longName') and prefix:
            value = '{}_{}'.format(prefix, value)
        elif _ in ('at', 'attributeType'):
            if value in FORBIDDEN_ATTRIBUTE_TYPES:
                LOGGER.warning('Ignoring forbidden attributeType {}.'.format(
                    value))
                value = None
        elif _ in ('dt', 'dataType'):
            if value in FORBIDDEN_DATA_TYPES:
                LOGGER.warning('Ignoring forbidden attributeType {}.'.format(
                    value))
                value = None

        LOGGER.debug(
            '{}{}: {} ({})'.format(SPACE * 3, _, value, type(value)))
        if value is not None:
            kwargs[_] = value

    LOGGER.debug('{} kwargs:'.format(attr))
    # pprint.pprint(kwargs)

    at = kwargs.get('at')
    dt = kwargs.get('dt')
    if at and dt:
        raise ValueError('Both at ({}) and dt ({}) detected: '.format(at, dt))
    return kwargs


def add_kwarg_attribute(dest_item, **kwargs):
    """
    Function that allows creating a new dynamic attribute with same keyword
    arguments as usually maya uses but returns the newly created attribute
    :return: new pymel attribute instance
    :rtype: pm.Attribute
    """
    long_name = kwargs.get('ln')
    new_full_attr_name = f'{dest_item}.{long_name}'
    if pm.objExists(new_full_attr_name):
        raise AttributeNameError(f'An attribute named: \'{new_full_attr_name}\''
                                 f' already exists.')
    LOGGER.debug(f'pm.addAttr(\'{dest_item}\', **{kwargs})')
    pm.addAttr(dest_item, **kwargs)
    new_attr = pm.Attribute(new_full_attr_name)
    LOGGER.debug(f'Returning new_attr \'{new_attr}\' ({type(new_attr)}))')
    return new_attr
