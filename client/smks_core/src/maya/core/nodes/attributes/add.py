from __future__ import annotations

# Standard Libraries
from typing import TypedDict, Any

# Maya
from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.maths import AXES
from smks_core.src.smks_utils.maths.scalars.utils import clamp
from smks_core.src.smks_utils.python.strings import get_attr_nice_name

# Core - Exceptions
from smks_core.src.exceptions import AttributeNameError
from . import NewAttributeSettings

# Local Relative Imports
from .constants import (MAYA_ATTRIBUTE_TO_PYTHON_TYPE, MULTI_ATTRIBUTE_TYPES,
                        MULTI_TO_SIMPLE_TYPES,
                        NUMERIC_ATTRIBUTE_TYPES)
from .enums import MayaAttributeType, CustomMayaAttributeType, AttributeType
from .new_attribute_settings_utils import normalize_attribute


# region Public Function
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


def _resolve_names(name: str | None, attr_length: int,
                   children: list[str] | list[NewAttributeSettings] | None=None
                   ) -> list[str]:
    """

    Args:
        name: Either long (ln) or nice name (nn).
        attr_length:
        children:

    Returns:

    """
    if name is None:
        return []

    resolved_lns = [name]
    if attr_length == 1:
        return resolved_lns

    # if children:
    #     for child in children:
    #         resolved_lns.append(normalize_attribute(child))
    #     return resolved_lns
    if children:
        for child in children:
            child_name = normalize_attribute(child)
            resolved_lns.append(child_name)
            if isinstance(child, NewAttributeSettings):
                child_length = _resolve_attr_length(child.attribute_type,
                                                    children=None)
                # Recurse to get axis-suffixed sub-names (e.g. "secondX", "secondY", "secondZ")
                child_names = _resolve_names(child_name, child_length,
                                             children=None)
                resolved_lns.extend(child_names[1:])  # [1:] to skip the parent already appended
        return resolved_lns

    else:
        return resolved_lns + [f'{name}{axis}'
                               for i, axis in zip(range(attr_length), AXES)]


def _resolve_types(
        attr_type: MayaAttributeType,
        resolved_attr_length: int,
        children: list[str] | list[NewAttributeSettings] |None
) -> list[MayaAttributeType]:
    resolved_types = [attr_type]

    if attr_type is MayaAttributeType.COMPOUND:
        if not children:
            raise ValueError(f"Expected children, got: {children}")
        for child in children:
            assert isinstance(child, NewAttributeSettings)
            child_length = _resolve_attr_length(child.attribute_type,
                                                children=None)
            resolved_types.extend(_resolve_types(child.attribute_type,
                                                 child_length,
                                                 children=None))
        return resolved_types

    simple_type = MULTI_TO_SIMPLE_TYPES.get(attr_type)
    if simple_type is None:
        return resolved_types

    if simple_type.value in attr_type.value:
        for i in range(resolved_attr_length):
            resolved_types.append(simple_type)
        return resolved_types
    raise RuntimeError(f"Failed to resolve type for: {attr_type=}, "
                       f"{resolved_attr_length=}, {children=}")


def _resolve_attr_length(attr_type: MayaAttributeType, children):

    if attr_type is MayaAttributeType.COMPOUND:
        return len(children)

    if not attr_type in MULTI_ATTRIBUTE_TYPES:
        return 1

    last_character = attr_type.value[-1]
    if last_character.isdigit():
        return int(last_character)   # e.g. convert "double3" into 3 integer
    raise NotImplemented


def _resolve_parents(resolved_types, resolved_lns, root_parent) -> list[str]:
    parents = []
    parent_stack = [[root_parent, len(resolved_types)]]

    for resolved_type, resolved_ln in zip(resolved_types, resolved_lns):
        while parent_stack[-1][1] == 0:
            parent_stack.pop()

        parents.append(parent_stack[-1][0])
        parent_stack[-1][1] -= 1

        if resolved_type is MayaAttributeType.COMPOUND:
            # Count how many entries this compound owns = everything remaining
            # that was decremented from the parent above
            remaining = len(resolved_types) - len(parents)
            parent_stack.append([resolved_ln, remaining])
        elif resolved_type in MULTI_ATTRIBUTE_TYPES:
            child_count = int(resolved_type.value[-1])
            parent_stack.append([resolved_ln, child_count])
    return parents


class AttrDefinition(TypedDict, total=False):
    # Standard Maya args
    ln: str
    nn: str | None
    at: str
    dt: str | None
    en: str | None
    dv: Any
    min: float | None
    max: float | None
    p: str | None
    multi: bool
    keyable: bool
    channelBox: bool
    numberOfChildren: int | None
    # Control flags
    lock: bool


def _apply_channel_box(main_attr, channel_box, keyable):
    cmds.setAttr(main_attr, channelBox=channel_box, keyable=keyable)


def add_attr(maya_node: str,
             attr_type: AttributeType,
             ln: str,
             nn: str=None,
             en: str=None,
             min_value: float=None,
             max_value: float=None,
             dv: float=None,
             parent: str=None,
             children: list[str] | list[NewAttributeSettings]=None,
             channel_box: bool=True,
             keyable: bool=True,
             multi: bool=False,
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
        multi: Set to True to create multi attribute. Defaults to False.
        lock: lock the newly created attribute

    Returns:
        New custom attribute

    Raises:
        NameError: if item already has an attribute named ln
        NameError: if given ln argument is empty
        TypeError: if given ln argument is not of string_types
    """
    _validate_node(maya_node)
    _validate_attribute_type(attr_type)
    _validate_attribute_name(ln)
    _ensure_attribute_does_not_already_exist(f'{maya_node}.{ln}')

    resolved_attr_length = _resolve_attr_length(attr_type, children)
    resolved_lns = _resolve_names(ln, resolved_attr_length, children)
    resolved_nns = _resolve_names(nn, resolved_attr_length, children)
    resolved_types = _resolve_types(attr_type, resolved_attr_length, children)
    resolved_dvs = _normalize_default_values(dv, min_value, max_value,
                                             attr_type, resolved_attr_length)

    for resolved_dv in resolved_dvs:
        LOGGER.debug(f"Checking {resolved_dv=} for: {ln=} of type: "
                     f"{attr_type=}")
        if resolved_dv is not None:
            if min_value:
                assert min_value <= resolved_dv
            if max_value:
                assert resolved_dv <= max_value

    resolved_parents = _resolve_parents(resolved_types, resolved_lns, parent)

    attrs_kwargs = []
    for index, resolved_type in enumerate(resolved_types):
        resolved_ln = resolved_lns[index]
        resolved_parent = resolved_parents[index]

        spec: AttrDefinition = {"ln": resolved_ln,
                                "keyable": keyable,
                                "multi": multi}

        spec.update(_resolve_nn(resolved_nns, index))
        spec.update(_resolve_parent(resolved_parent))
        spec.update(_resolve_type(resolved_type))
        spec.update(_resolve_number_of_children(resolved_type, children))
        spec.update(_resolve_numeric_args(resolved_type, min_value, max_value,
                                          dv, resolved_dvs, index))
        spec.update(_resolve_enum_args(resolved_type, en))
        spec.update(_resolve_separator_args(resolved_type, ln))
        attrs_kwargs.append(spec)

    attr_names = add_attributes(maya_node, attrs_kwargs)

    main_attr = attr_names[0]

    _apply_default_values(main_attr, resolved_dvs)
    _apply_channel_box(main_attr, channel_box, keyable)
    _apply_lock_state(attr_names,
                      attr_type is CustomMayaAttributeType.SEPARATOR or lock)

    return main_attr

def add_separator(maya_node: str, name: str) -> str:
    """Add a Separator Attribute to given item."""
    return add_attr(maya_node, attr_type=CustomMayaAttributeType.SEPARATOR,
                    ln=name)
# endregion


# region Private Functions
def _validate_attribute_type(attr_type: AttributeType):
    if not isinstance(attr_type, AttributeType):
        raise TypeError(f'Expected an attribute type of type '
                        f'AttributeType, '
                        f'got: {attr_type} of type: {type(attr_type)}.')


def _validate_node(node: str):
    if not node:
        raise ValueError(f'Expected an item, got: {node}')
    if not isinstance(node, str):
        raise TypeError(f"Expected a maya_node of type str, got: {node} of "
                        f"type: {type(node)}")


def _validate_attribute_name(ln: str):
    if not ln:
        raise NameError(f'Expected an attribute long name, got {ln}.')
    if not isinstance(ln, str):
        raise TypeError(f'Expected a string long name, got {type(ln)}.')
    for forbidden_character in '.|':
        if forbidden_character in ln:
            raise NameError(f"Attribute long name '{ln}' contains forbidden "
                            f"character '{forbidden_character}'")


def _ensure_attribute_does_not_already_exist(full_attribute_name: str):
    if cmds.objExists(full_attribute_name):
        raise AttributeNameError(f'An attribute named {full_attribute_name} '
                                 f'already exists.')


def _normalize_default_values(dv: int | float | list | tuple,
                              min_value: int | float,
                              max_value: int | float,
                              attr_type: MayaAttributeType,
                              resolved_attr_length: int) -> list:
    """
    Standardizes default values into a list format.
    Scalars are expanded to a list of three.
    """
    if dv is None:
        return []

    if isinstance(dv, (list, tuple)):
        if not 1 <= len(dv) <= 3:
            raise ValueError(f'Default value list length must be 1-3, got: '
                             f'{len(dv)}.')
        return [clamp(_dv, min_value, max_value) for _dv in dv]

    if isinstance(dv, (float, int)):
        fixed_dv = clamp(dv, min_value, max_value)
        return [fixed_dv] * resolved_attr_length

    if not attr_type in MULTI_ATTRIBUTE_TYPES:
        formatted_dv = _format_dv(attr_type, dv)
        fixed_dv = clamp(formatted_dv, min_value, max_value)
        return [fixed_dv]

    raise TypeError(f"Unsupported type for default value: {type(dv)}")


def _format_dv(attr_type: MayaAttributeType, dv: bool | int | float | str |
                                                 list[str]):
    """
    Return given dv value of the appropriate python type based on given maya
    attr_type and pymel mapped rigging.
    """
    LOGGER.debug(f'Formatting dv "{dv}" of type "{type(dv)}"...')
    python_type = MAYA_ATTRIBUTE_TO_PYTHON_TYPE[attr_type]
    return None if python_type is None else python_type(dv)


def _resolve_numeric_args(
        resolved_type: MayaAttributeType,
        min_value: int | float,
        max_value: int | float,
        dv: int | float,
        resolved_dvs: list[int | float],
        index: int) -> dict[str, bool | int | float | str | list]:

    if not resolved_type in NUMERIC_ATTRIBUTE_TYPES:
        return {}

    args = {}
    if min_value is not None:
        args['min'] = min_value

    if max_value is not None:
        args['max'] = max_value

    if dv is not None:
        args['dv'] = clamp(dv, min_value, max_value)

    if resolved_type in MULTI_ATTRIBUTE_TYPES:
        return args

    if resolved_dvs:
        # Need to ignore first smart_type which is multi
        args['dv'] = resolved_dvs[index - 1]

    return args

def _resolve_enum_args(resolved_type, en: str) -> dict[str, Any]:
    if resolved_type == MayaAttributeType.ENUM:
        return {"en": en,
                "minValue": 0,
                "maxValue": len(en.split(":")),
                "hasMinValue": False,
                "hasMaxValue": False}
    return {}


def _resolve_type(resolved_type: MayaAttributeType) -> dict[str, str]:
    type_key = "a"  # attribute type
    if resolved_type in (MayaAttributeType.STRING,
                         MayaAttributeType.STRING_ARRAY):
        type_key = "d"  # data type

    return {f"{type_key}t": resolved_type.value}


def _resolve_number_of_children(resolved_type: MayaAttributeType,
                                children: list):
    if resolved_type is MayaAttributeType.COMPOUND:
        return {"numberOfChildren": len(children)}
    return {}


def _resolve_nn(resolved_nns: list[str], index: int) -> dict[str: str]:
    if resolved_nns:
        return {"nn": resolved_nns[index]}
    return {}


def _resolve_separator_args(resolved_type: MayaAttributeType,
                            ln: str) -> dict[str, Any]:
    if resolved_type is CustomMayaAttributeType.SEPARATOR:
        nice_name = get_attr_nice_name(ln)
        space = " " * 10
        return {"at": MayaAttributeType.ENUM.value,
                "en": " ",
                "nn": f"[{nice_name}]{space}"}
    return {}


def _resolve_parent(resolved_parent: str | None) -> dict[str, str]:
    if resolved_parent:
        return {'p': resolved_parent}
    return {}


def _apply_default_values(main_attr, smart_dvs):
    if smart_dvs:  # Set default Value
        cmds.setAttr(main_attr, *smart_dvs)


def _apply_lock_state(attr_names, lock):
    if not lock:
        return
    for attr_name in attr_names:
        cmds.setAttr(attr_name, lock=lock)
# endregion
