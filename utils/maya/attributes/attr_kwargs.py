from smks_core.logging import LOGGER, Indent, SPACE
import pymel.core as pm
import maya.cmds as mc
import pprint


def get_attr_kwargs(attr):
    """
    Return keyword arguments (kwargs) that allow to replicate given
    Maya attribute
    :param attr: original attribute
    :type attr: pm.Attribute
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

        value = None
        if _ == 'dt':
            kwargs_at_value = kwargs.get('at')
            LOGGER.debug('kwargs_at_value: {}'.format(kwargs_at_value))
            if kwargs_at_value:
                LOGGER.info('attribute type has already been queried!')
            # and value == ['TdataNumeric']
            value = None
            continue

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

        if _ == 'parent':
            LOGGER.info('value: {} ({})'.format(value, type(value)))
            LOGGER.info('attr: {} ({})'.format(attr, type(attr)))

            value_name = value.attrName(includeNode=True)
            attr_name = attr.attrName(includeNode=True)
            LOGGER.info('value_name: {}'.format(value_name))
            LOGGER.info('attr_name: {}'.format(attr_name))

            value = None

        LOGGER.debug(
            '{}{}: {} ({})'.format(SPACE * 3, _, value, type(value)))
        if value is not None:
            kwargs[_] = value

    LOGGER.debug('{} kwargs:'.format(attr))
    pprint.pprint(kwargs)
    return kwargs


def update_kwargs_for_explicit_long_name(kwargs, explicit_label, indent=0):
    """
    Return an addAttr kwargs dict's ln value, using given explicit_label to
    avoid redundant attribute name
    :return: updated kwargs dict
    :rtype: dict
    """
    ind = Indent(indent)
    current_ln = kwargs.get('ln')
    LOGGER.debug('{}current_ln: {}'.format(ind.nt(2), current_ln))

    kwargs['ln'] = '{}_{}'.format(
        explicit_label,
        current_ln)

    LOGGER.debug('{}kwargs.get(\'ln\'): {}'.format(
        ind.nt(3), kwargs.get('ln')))
    return kwargs


def add_kwarg_attribute(dest_item, **kwargs):
    """
    Function that allows creating a new dynamic attribute with same keyword
    arguments as usually maya uses but returns the newly created attribute
    :return: new pymel attribute instamce
    :rtype: pm.Attribute
    """
    new_full_attr_name = '{}.{}'.format(dest_item, kwargs.get('ln'))
    if pm.objExists(new_full_attr_name):
        raise NameError('An attribute name {} already exists.'.format(
            new_full_attr_name))
    LOGGER.debug('pm.addAttr(\'{}\', **{})'.format(dest_item, kwargs))
    pm.addAttr(dest_item, **kwargs)
    new_attr = pm.Attribute(new_full_attr_name)
    LOGGER.debug('Returning new_attr \'{}\' ({}))'.format(
        new_attr, type(new_attr)))
    return new_attr