# Standard Libraries
from typing import Any

# Maya
from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER, get_
from smks_core.src.smks_utils.maths import AXES
from smks_core.src.smks_utils.maths.scalars.utils import clamp
from smks_core.src.smks_utils.python.strings import get_attr_nice_name

# Core - Exceptions
from smks_core.src.exceptions import AttributeNameError

# Local Relative Imports
from .constants import (MAYA_ATTRIBUTE_TO_PYTHON_TYPE, MULTI_ATTRIBUTE_TYPES,
                        MULTI_TO_SIMPLE_TYPES,
                        NUMERIC_ATTRIBUTE_TYPES)
from .enums import MayaAttributeType, CustomMayaAttributeType, AttributeType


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
                   children: list[str] | None=None) -> list[str]:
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

    if children:
        return resolved_lns + children
    else:
        return resolved_lns + [f'{name}{axis}'
                               for i, axis in zip(range(attr_length), AXES)]


def _resolve_types(attr_type: MayaAttributeType,
                   resolved_attr_length: int,
                   children: list[str] | None) -> list[MayaAttributeType]:
    resolved_types = [attr_type]

    attr_type_name = attr_type.value
    simple_type = MULTI_TO_SIMPLE_TYPES.get(attr_type)
    if simple_type is None:
        return [attr_type]

    simple_type_name = simple_type.value

    if simple_type_name in attr_type_name:
        for i in range(resolved_attr_length):
            resolved_types.append(simple_type)
    elif attr_type is MayaAttributeType.COMPOUND:
        resolved_types.append(simple_type)
    else:
        default_type = MayaAttributeType.BOOL
        if not children:
            raise ValueError(f"Expected children, got: {children}")
        for child in children:
            resolved_types.append(default_type)
    return resolved_types


def _resolve_attr_length(attr_type: MayaAttributeType, children):

    if not attr_type in MULTI_ATTRIBUTE_TYPES:
        return 1

    if attr_type is MayaAttributeType.COMPOUND:
        return len(children)

    last_character = attr_type.value[-1]
    if last_character.isdigit():
        return int(last_character)   # e.g. convert "double3" into 3 integer
    raise NotImplemented


def _resolve_parents(resolved_types, resolved_lns, root_parent) -> list[str]:
    parents = []

    current_parent = root_parent
    for resolved_type, resolved_ln in zip(resolved_types, resolved_lns):
        parents.append(current_parent)

        if all([resolved_type in NUMERIC_ATTRIBUTE_TYPES,
                resolved_type in MULTI_ATTRIBUTE_TYPES]):
            current_parent = resolved_ln

    return parents


from typing import TypedDict, Optional, Any, Union

class AttrDefinition(TypedDict, total=False):
    # Standard Maya args
    ln: str
    nn: Optional[str]
    at: str
    dt: Optional[str]
    en: Optional[str]
    dv: Any
    min: Optional[float]
    max: Optional[float]
    p: Optional[str]
    multi: bool
    keyable: bool
    channelBox: bool
    numberOfChildren: Optional[int]
    # Control flags
    lock: bool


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
    _ensure_smart_args_cardinality(resolved_lns, resolved_types)
    resolved_dvs = _normalize_default_values(dv, min_value, max_value,
                                             attr_type, resolved_attr_length)

    for resolved_dv in resolved_dvs:
        LOGGER.info(f"Checking {resolved_dv=} for: {ln=} of type: "
                    f"{attr_type=}")
        if resolved_dv is not None:
            if min_value:
                assert min_value <= resolved_dv
            if max_value:
                assert resolved_dv <= max_value

    resolved_parents = _resolve_parents(resolved_types, resolved_lns, parent)

    attrs_kwargs = []
    for index, (resolved_type, resolved_ln, resolved_parent) in enumerate(
            zip(resolved_types, resolved_lns, resolved_parents)):

        # attrs_kwargs.append({"ln": resolved_ln, "keyable": keyable,
        #                      **_resolve_nn(resolved_nns, index),
        #                      **_resolve_parent(resolved_parent),
        #                      **_resolve_type(resolved_type),
        #                      **_resolve_multi(resolved_type, multi),
        #                      **_resolve_number_of_children(resolved_type,
        #                                                    children),
        #                      **_resolve_numeric_args(resolved_type, min_value,
        #                                              max_value, dv,
        #                                              resolved_dvs, index),
        #                      **_resolve_enum_args(resolved_type, en),
        #                      **_resolve_separator_args(resolved_type, ln)})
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
    _apply_lock_state(attr_names,
                      attr_type is CustomMayaAttributeType.SEPARATOR or lock)

    return main_attr
# endregion


# region Private Functions
def _validate_attribute_type(attr_type: AttributeType):
    if not isinstance(attr_type, (MayaAttributeType, CustomMayaAttributeType)):
        raise TypeError(f'Expected an attribute type of type '
                        f'MayaAttributeType or CustomMayaAttributeType, '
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


def _ensure_smart_args_cardinality(resolved_lns: list[str],
                                   resolved_types: list):
    if len(resolved_lns) != len(resolved_types):
        LOGGER.warning('resolved_lns:')
        for smart_ln in resolved_lns:
            LOGGER.warning(f'{get_(1)}- {smart_ln}')
        LOGGER.warning('resolved_types:')
        for smart_type in resolved_types:
            LOGGER.warning(f'{get_(1)}- {smart_type}')
        raise ValueError(f'Amounts of longs names ({len(resolved_lns)}) and '
                         f'attribute_types ({len(resolved_types)}) do not '
                         f'match!')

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
