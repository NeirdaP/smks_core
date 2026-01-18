# Maya
from typing import Any

from maya import cmds

from smks_core.src.exceptions import AttributeNameError
# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER, get_
from smks_core.src.smks_utils.maths import AXES
from smks_core.src.smks_utils.maths.scalars.utils import clamp
from smks_core.src.smks_utils.python.strings import get_attr_nice_name

# Local Relative Imports
from .constants import (MAYA_ATTRIBUTE_TO_PYTHON_TYPE, MULTI_ATTRIBUTE_TYPES, MULTI_TO_SIMPLE_TYPES,
                        NUMERIC_ATTRIBUTE_TYPES)
from .enums import MayaAttributeType, CustomMayaAttributeType, AttributeType


def format_dv(attr_type: MayaAttributeType, dv: bool | int | float | str |
                                                list[str]):
    """
    Return given dv value of the appropriate python type based on given maya
    attr_type and pymel mapped rigging.
    """
    LOGGER.debug(f'Formatting dv "{dv}" of type "{type(dv)}"...')
    python_type = MAYA_ATTRIBUTE_TO_PYTHON_TYPE[attr_type]
    return None if python_type is None else python_type(dv)


def add_attributes(maya_node: str, kwargs_list: list[dict]) -> list[str]:
    """
    Add all attributes in a row (because of maya API) and return them as a
    list where index 0 it the parent attribute followed by children attributes.
    Args:
        maya_node:
        kwargs_list:

    Returns:

    """
    attr_names = []
    for kwargs in kwargs_list:
        full_attribute_name = f'{maya_node}.{kwargs["ln"]}'
        if 'keyable' in kwargs:
            keyable = kwargs.get('keyable')
            if keyable is None:
                raise ValueError(f'Expected an int value, got: {keyable}')
        cmds.addAttr(maya_node, **kwargs)
        attr_names.append(full_attribute_name)
    return attr_names


def validate_attribute_type(attr_type: AttributeType):
    if not isinstance(attr_type, (MayaAttributeType, CustomMayaAttributeType)):
        raise TypeError(f'Expected an attribute type of type '
                        f'MayaAttributeType or CustomMayaAttributeType, '
                        f'got: {attr_type} of type: {type(attr_type)}.')


def validate_node(node: str):
    if not node:
        raise ValueError(f'Expected an item, got: {node}')
    if not isinstance(node, str):
        raise TypeError(f"Expected a maya_node of type str or Transform, "
                        f"got: {node} of type: {type(node)}")


def validate_attribute_name(ln: str):
    if not ln:
        raise NameError(f'Expected an attribute long name, got {ln}.')
    if not isinstance(ln, str):
        raise TypeError(f'Expected a string long name, got {type(ln)}.')
    for forbidden_character in '.|':
        if forbidden_character in ln:
            raise NameError(f"Attribute long name '{ln}' contains forbidden "
                            f"character '{forbidden_character}'")


def validate_attribute_does_not_already_exist(full_attribute_name: str):
    if cmds.objExists(full_attribute_name):
        raise AttributeNameError(f'An attribute named {full_attribute_name} '
                                 f'already exists.')


def validate_smart_arguments(smart_lns: list[str], smart_types: list):
    if len(smart_lns) != len(smart_types):
        LOGGER.warning('smart_lns:')
        for smart_ln in smart_lns:
            LOGGER.warning(f'{get_(1)}- {smart_ln}')
        LOGGER.warning('smart_types:')
        for smart_type in smart_types:
            LOGGER.warning(f'{get_(1)}- {smart_type}')
        raise RuntimeError(f'Amounts of longs names ({len(smart_lns)}) and'
                           f' attribute_types ({len(smart_types)}) do not '
                           f'match!')


def get_smart_arguments(attr_type, ln, nn, children, dv, min_value, max_value):
    smart_types = [attr_type]
    smart_lns = [ln]
    smart_nns = [nn] if nn else []
    smart_dvs = []

    # Multi Attributes --------------------------------------------------------
    attr_length = 1
    if attr_type in MULTI_ATTRIBUTE_TYPES:
        # attr_type needs to change for children
        # simple_type = 'double'
        attr_type_name = attr_type.value
        simple_type = MULTI_TO_SIMPLE_TYPES.get(attr_type)
        simple_type_name = simple_type.value

        if attr_type_name[-1].isdigit():
            attr_length = int(attr_type_name[-1])

        if simple_type_name in attr_type_name:
            for i in range(attr_length):
                smart_types.append(simple_type)
        elif attr_type is MayaAttributeType.COMPOUND:
            pass
        else:
            default_type = MayaAttributeType.BOOL
            if not children:
                raise ValueError(f"Expected children, got: {children}")
            for child in children:
                smart_types.append(default_type)

        # ln needs to change for children -------------------------------------
        if not children:
            for i in range(attr_length):
                axis = AXES[i]
                smart_lns.append(f'{ln}{axis}')
                if nn:
                    smart_nns.append(f'{nn}{axis}')
        else:
            for child in children:
                # smart_lns.append('{}{}'.format(ln, child))
                smart_lns.append(f'{child}')
                if nn:
                    # smart_nns.append('{}{}'.format(nn, child))
                    smart_nns.append(f'{child}')

        validate_smart_arguments(smart_lns, smart_types)
        smart_dvs = get_multi_smart_dv(dv) if dv else []
    else:
        # string attributes
        if dv is not None:
            formatted_dv = format_dv(attr_type, dv)
            fixed_dv = clamp(formatted_dv, min_value, max_value)
            smart_dvs.append(fixed_dv)

    return smart_types, smart_lns, smart_nns, smart_dvs


def get_numeric_args(smart_type: MayaAttributeType,
                     smart_parent: str,
                     min_value: int | float,
                     max_value: int | float,
                     dv: int | float,
                     smart_dvs: list[int | float],
                     en: str,
                     n: int) -> dict[str, bool | int | float | str | list]:
    args = {'at': smart_type.value}
    if smart_parent:
        args['p'] = smart_parent

    if min_value is not None:
        args['min'] = min_value

    if max_value is not None:
        args['max'] = max_value

    if dv is not None:
        args['dv'] = clamp(dv, min_value, max_value)

    if smart_type in MULTI_ATTRIBUTE_TYPES:
        return args

    if len(smart_dvs):
        # Need to ignore first smart_type which is multi
        args['dv'] = smart_dvs[n - 1]
    if smart_type == MayaAttributeType.ENUM:
        print(f"en: {en}")
        if not en or not isinstance(en, str):
            raise ValueError(f'Expected a string enum sequence, got: {en}')
        args['en'] = en
        args['minValue'] = 0
        args['maxValue'] = len(en.split(':'))
        args['hasMinValue'] = False
        args['hasMaxValue'] = False
    return args


def get_separator_args(ln) -> dict[str, Any]:
    nice_name = get_attr_nice_name(ln)
    space = " " * 10
    return {"at": MayaAttributeType.ENUM.value,
            "en": " ",
            "nn": f"[{nice_name}]{space}"}


def get_kwargs_settings(ln, children, smart_ln, keyable, smart_nns, smart_type,
                        smart_parent, min_value, max_value, dv, smart_dvs,
                        en, n: int) -> dict[str, bool | int | float | str]:
    kwargs = {"ln": smart_ln, "keyable": keyable}

    if smart_nns:
        kwargs["nn"] = smart_nns[n]

    if smart_type in NUMERIC_ATTRIBUTE_TYPES:
        kwargs.update(
            get_numeric_args(smart_type, smart_parent, min_value, max_value,
                             dv, smart_dvs, en, n))

    elif smart_type in (MayaAttributeType.STRING,
                        MayaAttributeType.STRING_ARRAY):
        kwargs["dt"] = smart_type.value
    elif smart_type is MayaAttributeType.MULTI:
        kwargs["at"] = MayaAttributeType.MESSAGE.value
        kwargs["multi"] = True
    elif smart_type is CustomMayaAttributeType.SEPARATOR:
        kwargs.update(get_separator_args(ln))
    elif smart_type is MayaAttributeType.COMPOUND:
        kwargs["at"] = MayaAttributeType.COMPOUND.value
        kwargs["numberOfChildren"] = len(children)
    elif smart_type is MayaAttributeType.MESSAGE:
        kwargs["at"] = smart_type.value
    else:
        raise TypeError(f"Unrecognized smart_type '{smart_type}'.")
    return kwargs


def apply_default_values(main_attr, smart_dvs):
    if smart_dvs:  # Set default Value
        cmds.setAttr(main_attr, *smart_dvs)


def apply_lock_state(attr_names, lock):
    if not lock:
        return
    [cmds.setAttr(_, lock=lock) for _ in attr_names]


def add_attr(maya_node: str,
             attr_type: AttributeType,
             ln: str,
             nn: str=None,
             en: str=None,
             min_value: float=None,
             max_value: float=None,
             dv: float=None,
             parent: str=None,
             children: list=None,
             channel_box: bool=True,
             keyable: bool=True,
             lock: bool=False) -> str:
    """
    Add a new Maya custom attr to given item.
    Args:
        maya_node: maya item
        attr_type: maya attribute type
        ln: long name of the new attribute
        nn: nice name of the new attribute (optional)
        en: enum sequence string (using ':' separators)
        min_value: minimum value (optional)
        max_value: maximum value (optional)
        dv: default value (optional)
        parent: parent attribute
        children: list of children attributes
        channel_box: display attribute in the channel box
        keyable: make attribute keyable
        lock: lock the newly created attribute

    Returns:
        New custom attribute

    Raises:
        NameError: if item already has an attribute named ln
        NameError: if given ln argument is empty
        TypeError: if given ln argument is not of string_types
    """
    validate_node(maya_node)
    validate_attribute_type(attr_type)
    validate_attribute_name(ln)
    validate_attribute_does_not_already_exist(f'{maya_node}.{ln}')

    maya_node = str(maya_node)

    smart_types, smart_lns, smart_nns, smart_dvs = get_smart_arguments(
            attr_type, ln, nn, children, dv, min_value, max_value)

    # Define new attributes arguments list ------------------------------------
    attrs_kwargs = []
    smart_parent = parent
    lock = False
    for n, (smart_type, smart_ln) in enumerate(zip(smart_types, smart_lns)):
        kwargs = get_kwargs_settings(ln,
                                     children,
                                     smart_ln,
                                     keyable,
                                     smart_nns,
                                     smart_type,
                                     smart_parent,
                                     min_value,
                                     max_value,
                                     dv,
                                     smart_dvs,
                                     en,
                                     n)
        if all([smart_type in NUMERIC_ATTRIBUTE_TYPES,
                smart_type in MULTI_ATTRIBUTE_TYPES]):
            smart_parent = smart_ln
        if smart_type is CustomMayaAttributeType.SEPARATOR:
            lock = True
        attrs_kwargs.append(kwargs)

    attr_names = add_attributes(maya_node, attrs_kwargs)
    main_attr = attr_names[0]

    apply_default_values(main_attr, smart_dvs)
    apply_lock_state(attr_names, lock)

    return main_attr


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
