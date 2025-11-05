# Standard Libraries
from typing import List, Dict, Any

# Maya
from maya import cmds

# Pymel
from pymel import core as pm
from pymel.core import Attribute

# Core
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.maya_exceptions import LockedMayaAttributeError
from smks_core.src.maya.nodes.attributes.enums import MayaAttrArg

# Python
from smks_core.src.smks_utils.python import check_types


def check_input_attrs(source_attrs: List[str], dest_attrs: List[str]):
    """
    Args:
        source_attrs:
        dest_attrs:

    Raises:
        ValueError: if source_attrs and dest_attrs are not the same length.
    """
    check_types(source_attrs, str, 'source_attrs')
    check_types(dest_attrs, str, 'dest_attrs')
    src_amount = len(source_attrs)
    dest_amount = len(dest_attrs)
    if src_amount != dest_amount:
        raise ValueError(f'Expected same list lengths, got: {src_amount} '
                         f'source attributes and {dest_amount} destination '
                         f'attributes.')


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


def _check_kwargs(kwargs: Dict[str, Any]):
    """
    Args:
        kwargs:

    Raises:
        ValueError: if kwargs dict contains both AttributeType (at) and
        DataType (dt) keyword arguments, as it is illegal in Maya.
    """
    at = kwargs.get(MayaAttrArg.AT.value)
    dt = kwargs.get(MayaAttrArg.DT.value)
    if at and dt:
        raise ValueError(f'Both {MayaAttrArg.AT} ({at}) and {MayaAttrArg.DT} '
                         f'({dt}) detected.')


def is_attribute(attribute: str) -> bool:
    return '.' in attribute


def check_attribute(attribute: str):
    if not is_attribute(attribute):
        raise AttributeError(f'Expected an attribute containing a ".", got: '
                             f'"{attribute}".')
    if not cmds.objExists(attribute):
        raise AttributeError(f'Attribute: "{attribute}" does not exist.')


def is_connectable_attribute(attribute: str | Attribute) -> bool:
    """
    Return True if given attribute has no incoming_connection and False
    otherwise.

    """
    incoming_connections = cmds.listConnections(attribute, p=True, s=True,
                                                d=False) or []
    if incoming_connections:
        return False
    return True


def is_multi_attribute(attribute: str):
    check_attribute(attribute)
    return cmds.addAttr(attribute, q=True, multi=True)


def validate_attribute(attribute: str):
    """
    Make sure that given attribute can be reset.
    Args:
        attribute: Full attribute name.

    Raises:
        LockedMayaAttributeError: if attribute is locked.
    """
    for flag in ('lock',):
        info = cmds.getAttr(attribute, **{flag: True})
        if cmds.getAttr(attribute, **{flag: True}):
            raise LockedMayaAttributeError(f'{attribute} is locked.')
