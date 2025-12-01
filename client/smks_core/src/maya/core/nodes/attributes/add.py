from maya import cmds

from pymel import core as pm
from pymel.core import Attribute, PyNode

# Core - Utils
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER

from smks_core.src.maya.core.nodes.attributes.enums import (MayaAttributeType,
                                                            MayaAttrArg)

from smks_core.src.exceptions import AttributeNameError


def get_attr_nice_name(ln):
    return ' '.join([_.capitalize() for _ in ln.split('_')])


def get_fixed_dv(default_value, min_value, max_value):
    """
    Return the closest value from default value that stays within the min,
    max range.
    Args:
        default_value:
        min_value:
        max_value:

    Returns:

    """
    fixed_dv = default_value
    if min_value:
        fixed_dv = max(fixed_dv, min_value)
    if max_value:
        fixed_dv = min(fixed_dv, max_value)
    return fixed_dv


def format_dv(attr_type, dv):
    """
    Return given dv value of the appropriate python type based on given maya
    attr_type and pymel mapped rigging.
    """
    LOGGER.debug(f'Formatting dv "{dv}" of type "{type(dv)}"...')
    mapped_types = {
        MayaAttributeType.BOOL        : bool,
        MayaAttributeType.SHORT       : int,
        MayaAttributeType.LONG        : int,
        MayaAttributeType.ENUM        : int,
        MayaAttributeType.DOUBLE      : float,
        MayaAttributeType.STRING      : str,
        MayaAttributeType.STRING_ARRAY: [str],
        # 'double3': Vector,
        # 'matrix': Matrix,
    }
    if attr_type not in mapped_types:
        raise RuntimeError(f"attr_type '{attr_type}' is not in mapped_types"
                           f" {list(mapped_types.keys())}")
    python_type = mapped_types.get(attr_type)
    return None if python_type is None else python_type(dv)


def get_attr_names(item, attrs_args):
    """
    Given a list of attr_args (Maya Args), adds attributes to given item
    """
    attr_names = []
    for args in attrs_args:
        LOGGER.debug(f"{SPACE * 2}cmds.addAttr('{item}', **{args})")
        if 'keyable' in args:
            keyable = args.get('keyable')
            if keyable is None:
                raise ValueError(f'Expected an int value, got: {keyable}')
        cmds.addAttr(item.name(), **args)
        ln = args.get('ln')
        attr_name = f'{item}.{ln}'
        LOGGER.debug(f'{SPACE * 2}Added attr: {attr_name} '
                     f'({cmds.objExists(attr_name)})')
        attr_names.append(attr_name)

    for _ in attr_names:
        LOGGER.debug(f'{SPACE}- {_}')
    return attr_names


def get_multi_smart_dv(dv: list | tuple | float | int) -> list:
    """

    Args:
        dv:

    Returns:
        return a list of three times given dv if it's a float and dv otherwise.

    """
    smart_dvs = []
    if isinstance(dv, (list, tuple)):
        if len(dv) not in range(1, 4):
            raise ValueError(f'Length of default values list should be in '
                             f'range(1, 4), got: {len(dv)}.')
        # smart_dvs.append(list(dv))
        for value in dv:
            smart_dvs.append(value)
    elif isinstance(dv, (float, int)):
        smart_dvs = [dv] * 3
    return smart_dvs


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
    long_name = kwargs.get(MayaAttrArg.LN.value)
    new_full_attr_name = f'{dest_item}.{long_name}'
    if pm.objExists(new_full_attr_name):
        raise AttributeNameError(f'An attribute named: '
                                 f'\'{new_full_attr_name}\' already exists.')
    pm.addAttr(dest_item, **kwargs)
    return PyNode(new_full_attr_name)
