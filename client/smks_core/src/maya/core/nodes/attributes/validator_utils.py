# ─────────────────────────────────────────────────────────────
# Standard Libraries
from typing import Any

# ─────────────────────────────────────────────────────────────
# Maya
from maya import cmds

# ─────────────────────────────────────────────────────────────
# Core
from smks_core.src.smks_utils.python import check_types

# ─────────────────────────────────────────────────────────────
# Pymonk
from pymonk.src.core.exceptions.limb_models import LimbModelMultiAttributeError

# ─────────────────────────────────────────────────────────────
# Local Relative Imports
from .exceptions import LockedMayaAttributeError
from .enums import MayaAttrArg
from .new_attribute_settings import NewAttributeSettings


def check_input_attrs(source_attrs: list[str], dest_attrs: list[str]):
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


def check_kwargs(kwargs: dict[str, Any]):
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


def ensure_expected_multi_state(maya_attribute: str,
                                attribute_settings: NewAttributeSettings):
    """
    Ensure that given maya_attribute as the same multi state as attr_settings.
    Args:
        maya_attribute:
        attribute_settings:

    Returns:

    """
    expected_multi_state = attribute_settings.multi
    is_multi = is_multi_attribute(maya_attribute)
    if is_multi != expected_multi_state:
        raise LimbModelMultiAttributeError(
                f"Expected {expected_multi_state}, got {maya_attribute} with "
                f"state multi={is_multi}.")


def is_connectable_attribute(attribute: str) -> bool:
    """
    Return True if given attribute has no incoming_connection and False
    otherwise.

    """
    incoming_connections = cmds.listConnections(attribute, p=True, s=True,
                                                d=False) or []
    if incoming_connections:
        return False
    return True
