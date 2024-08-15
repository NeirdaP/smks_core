from pymel.core import Attribute

from smks_core.logging import LOGGER
import pymel.core as pm
import maya.cmds as mc

from smks_core.exceptions import AttributeNameError

FORBIDDEN_ATTRIBUTE_TYPES = ('Tdata', 'typed', )
FORBIDDEN_DATA_TYPES = ('TdataNumeric', 'double2')

LN = 'ln'
LONG_NAME = 'longName'
NN = 'nn'
AT = 'at'
ATTRIBUTE_TYPE = 'attributeType'
DT = 'dt'
DATA_TYPE = 'dataType'
EN = 'en'
KEYABLE = 'keyable'
HAS_MIN_VALUE = 'hasMinValue'
MIN_VALUE ='minValue'
HAS_MAX_VALUE ='hasMaxValue'
MAX_VALUE ='maxValue'
DV = 'dv''dv'
PARENT = 'parent'


def get_attr_kwargs(attr: Attribute, prefix: str=None) -> dict:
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
    if not isinstance(attr, Attribute):
        raise TypeError(f'Expected an attribute of type ({Attribute}), '
                        f'got: {type(attr)}')
    kwargs = {}
    for _ in (LN, NN, AT, DT, EN, KEYABLE, HAS_MIN_VALUE, MIN_VALUE,
              HAS_MAX_VALUE, MAX_VALUE, DV, PARENT):
        query_args = {_: True}
        try:
            value = pm.attributeQuery(attr.attrName(), n=attr.node(),
                                      **query_args)
        except TypeError as e:
            query_args['query'] = True
            try:
                value = pm.addAttr(str(attr), **query_args)
            except TypeError as e2:
                value = mc.addAttr(str(attr), **query_args)

        # value overrides
        if _ == PARENT:
            try:
                value_name = value.attrName(includeNode=True)
                attr_name = attr.attrName(includeNode=True)
                value = None
            except Exception as e:
                LOGGER.error(str(e))
        elif _ in (LN, LONG_NAME) and prefix:
            value = f'{prefix}_{value}'
        elif _ in (AT, ATTRIBUTE_TYPE):
            if value in FORBIDDEN_ATTRIBUTE_TYPES:
                value = None
        elif _ in (DT, DATA_TYPE):
            if value in FORBIDDEN_DATA_TYPES:
                value = None
        if value is not None:
            kwargs[_] = value
    at = kwargs.get(AT)
    dt = kwargs.get(DT)
    if at and dt:
        raise ValueError(f'Both {AT} ({at}) and {DT} ({dt}) detected.')
    return kwargs


def add_kwarg_attribute(dest_item, **kwargs) -> Attribute:
    """
    Function that allows creating a new dynamic attribute with same keyword
    arguments as usually maya uses but returns the newly created attribute.
    Args:
        dest_item:
        **kwargs:

    Returns:
        new pymel attribute instance.
    """
    long_name = kwargs.get(LN)
    new_full_attr_name = f'{dest_item}.{long_name}'
    if pm.objExists(new_full_attr_name):
        raise AttributeNameError(f'An attribute named: '
                                 f'\'{new_full_attr_name}\' already exists.')
    pm.addAttr(dest_item, **kwargs)
    new_attr = pm.PyNode(new_full_attr_name)
    return new_attr
