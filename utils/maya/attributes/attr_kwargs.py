from smks_core.logging import LOGGER, Indent, SPACE
import pymel.core as pm
import maya.cmds as mc
# import pprint

from smks_core.exceptions import AttributeNameError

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
        raise TypeError(f'Expected an attribute of type ({pm.Attribute}), got: '
                        f'{type(attr)}')
    kwargs = {}
    for _ in ('ln', 'nn', 'at', 'dt', 'en', 'keyable', 'hasMinValue',
              'minValue', 'hasMaxValue', 'maxValue', 'dv', 'parent'):
        query_args = {_: True}
        try:
            value = pm.attributeQuery(attr.attrName(), n=attr.node(),
                                      **query_args)
        except TypeError as e:
            LOGGER.warning(str(e))
            LOGGER.warning(f"Unable to query initial value for {_}, through "
                         "attributeQuery, using addAttr(q=True) instead")
            # value = ' '
            query_args['query'] = True
            LOGGER.warning(f'pm.addAttr(\'{str(attr)}\', **{query_args})')
            # Use maya.cmds instead of pymel because of error raising in pm
            try:
                value = pm.addAttr(str(attr), **query_args)
            except TypeError as e2:
                value = mc.addAttr(str(attr), **query_args)

        # value overrides
        if _ == 'parent':
            try:
                value_name = value.attrName(includeNode=True)
                attr_name = attr.attrName(includeNode=True)
                value = None
            except Exception as e:
                LOGGER.error(str(e))
        elif _ in ('ln', 'longName') and prefix:
            value = f'{prefix}_{value}'
        elif _ in ('at', 'attributeType'):
            if value in FORBIDDEN_ATTRIBUTE_TYPES:
                LOGGER.info(f'Ignoring forbidden attributeType {value}.')
                value = None
        elif _ in ('dt', 'dataType'):
            if value in FORBIDDEN_DATA_TYPES:
                LOGGER.info(f'Ignoring forbidden attributeType {value}.')
                value = None
        if value is not None:
            kwargs[_] = value
    at = kwargs.get('at')
    dt = kwargs.get('dt')
    if at and dt:
        raise ValueError(f'Both at ({at}) and dt ({dt}) detected: ')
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
    LOGGER.info(f'pm.addAttr(\'{dest_item}\', **{kwargs})')
    pm.addAttr(dest_item, **kwargs)
    new_attr = pm.Attribute(new_full_attr_name)
    LOGGER.debug(f'Returning new_attr \'{new_attr}\' ({type(new_attr)}))')
    return new_attr
