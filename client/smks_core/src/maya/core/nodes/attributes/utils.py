from __future__ import annotations

# Standard Libraries
from typing import Any

# Maya
from maya import cmds
import maya.api.OpenMaya as om

# Core - Utils
from smks_core.src.smks_utils.linguistics import SideName
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.maths import Vector2, Vector3
from smks_core.src.smks_utils.python import (serialize_dict, extract_digits,
                                             measure_elapsed_time)
from smks_core.src.exceptions import MissingResetAttributeError


# Core - Maya
from smks_core.src.maya.core.maths_utils import filter_fake_list_value
from smks_core.src.maya.core.constants import SIDE_TO_COLOR
from smks_core.src.maya.core.nodes.lock_utils import (restore_node_lock_state,
                                                      ensure_node_is_unlocked)
from smks_core.src.maya.rigging.reset_attributes import DV_TABLE

# Local
from .add import add_attr
from .constants import NON_RESETABLE_ATTRIBUTE_TYPES
from .data_format import Attribute
from .enums import MayaAttributeType, AttributeType
from .lock_utils import (unlock_attr, lock_attr, ensure_attribute_is_unlocked,
                         restore_attribute_lock_state)
from .new_attribute_settings import NewAttributeSettings
from .attribute_types import StringAttr
from .reset_utils import get_stored_reset_attr_data
from .validator_utils import check_attribute, is_attribute


def get_node_attrs(node: str, ignore_parents_for_multi=False,
                   short_names=False, unlocked=False,
                   user_defined=False) -> list[str]:
    """
    Get Item Attrs.

    Returns a list of given item's attributes
    Note: if optional 'ignore_parents_for_multi' argument is set to True,
    the returned list will never contain the multi attributes parent name
    (only it's children).
    """
    if not cmds.objExists(node):
        raise NameError(f"given item '{node}' doesn't exist")
    raw_item_attrs = cmds.listAttr(node,
                                 keyable=True,
                                 multi=False,
                                 shortNames=short_names,
                                 unlocked=unlocked,
                                 userDefined=user_defined,
                                 visible=True)
    if not raw_item_attrs:
        return []
    item_attrs = []
    if ignore_parents_for_multi:
        for raw_item_attr in raw_item_attrs:
            full_name = f'{node}.{raw_item_attr}'
            parent_attr = cmds.addAttr(full_name, q=True, parent=True)
            if raw_item_attr != parent_attr:
                item_attrs.append(raw_item_attr)
    else:
        item_attrs = list(raw_item_attrs)
    return item_attrs


def add_model_attribute(maya_node: str,
                        attribute: NewAttributeSettings) -> str:
    """
    Add a new attribute to item and set its default value.
    Args:
        maya_node:
        attribute:

    Returns:
        newly created Pymel attribute.
    """
    if not isinstance(attribute, NewAttributeSettings):
        raise TypeError(f"Expected a CustomAttribute, got: {attribute} of "
                        f"type: {type(attribute)}.")

    lock_state = ensure_node_is_unlocked(maya_node)
    new_attr = add_attr(maya_node,
                        attr_type=attribute.attribute_type,
                        ln=attribute.ln,
                        **attribute.get_add_attr_kwargs())
    restore_node_lock_state(maya_node, lock_state)
    return new_attr


def get_single_attr_data(item, attr, type_exceptions=('string',)):
    full_attr_name = f'{item}.{attr}'
    attr_type = cmds.getAttr(full_attr_name, type=True)

    tolerance = 0.00001

    if attr_type not in NON_RESETABLE_ATTRIBUTE_TYPES:
        current_value = cmds.getAttr(full_attr_name)

        user_defined = cmds.listAttr(full_attr_name, m=False, v=True, k=True,
                                     shortNames=True, ud=True)
        if user_defined:
            if attr_type in type_exceptions:
                raise TypeError(f'User Defined attribute {full_attr_name} is '
                                f'of type {attr_type} and will be ignored.')
            default_value = cmds.addAttr(full_attr_name, q=True, dv=True)
            if default_value is None:
                raise ValueError('User Defined attribute\'s Default value is '
                                 'None.')

            low_default = default_value - tolerance
            high_default = default_value + tolerance
            if not low_default < current_value < high_default:
                cmds.addAttr(full_attr_name, e=True, dv=current_value)
                default_value = cmds.addAttr(full_attr_name, q=True, dv=True)
        else:
            default_value = DV_TABLE.get(attr, None)
            if default_value is None:
                raise ValueError(f'Unable to get a proper default_Value for '
                                 f'attr {attr}')

            low_default = default_value - tolerance
            high_default = default_value + tolerance
            if not low_default < current_value < high_default:
                value = cmds.getAttr(full_attr_name)
                return value
    raise RuntimeError(f'Unable to define reset_attr_data for {full_attr_name}')


def get_reset_data_dict(item,
                        reset_attr_name: str,
                        type_exceptions=('string',)) -> dict:
    """
    Get Reset Attribute Data.
    Args:
        item: item to get reset_attr_data from
        reset_attr_name: naming convention (default Supamonks)
                type_exceptions: item rigging to ignore
        type_exceptions:


    Returns:
        Every default value that is not default (0, or 1 for scale)

    """
    reset_attr_data = {}

    # get keyable attrs
    attrs = get_node_attrs(item, short_names=True)
    if not attrs:
        return reset_attr_data

    # remove reset_attr_name from attrs
    if reset_attr_name in attrs:
        attrs.remove(reset_attr_name)

    # Fill reset_attr dict
    for attr in attrs:
        try:
            value = get_single_attr_data(item, attr,
                                         type_exceptions=type_exceptions)
            reset_attr_data[attr] = value
        except Exception:
            pass
    return reset_attr_data


def get_reset_data_dict_from_item(item: str,
                                  reset_attr_name: str) -> dict[str, Any]:
    try:
        # Get reset data dictionary
        data = get_reset_data_dict(item, reset_attr_name)
    except Exception as e:
        LOGGER.warning(str(e))
        data = {}
    return data


def store_reset_data_for_all_attributes(item: str, reset_attr_name: str):
    """Store Reset Attribute Data."""
    if not cmds.objExists(item):
        raise RuntimeError(f"item: {item} doesn't exist.")
    data = get_reset_data_dict_from_item(item, reset_attr_name)
    return store_reset_data(item, reset_attr_name, data)


@measure_elapsed_time
def attribute_exists(plug_string: str) -> bool:
    node, _, attr_path = plug_string.partition('.')
    if not attr_path:
        return False

    sel = om.MSelectionList()
    try:
        sel.add(node)
    except RuntimeError:
        return False

    fn = om.MFnDependencyNode(sel.getDependNode(0))
    root_attr = attr_path.split('[')[0].split('.')[0]

    if not fn.hasAttribute(root_attr):
        return False

    if '[' not in attr_path and '.' not in attr_path:
        return True

    # Complex plug (indexed or nested) — resolve the full path
    try:
        sel.add(plug_string)
        sel.getPlug(1)
        return True
    except RuntimeError:
        return False


def delete_attr(attribute: str) -> bool:
    """
    Safely deletes a Maya attribute by resolving node locks, attribute locks,
    and connected plug locks before deletion.
    """
    check_attribute(attribute)

    node = attribute.split('.')[0]

    # 1. Unlock Node
    node_lock = cmds.lockNode(node, q=True, lock=True)[0]
    if node_lock:
        cmds.lockNode(node, lock=False)

    # 2. Unlock Attribute and Connections
    unlock_attr(attribute)
    connections = set(cmds.listConnections(attribute, p=True) or [])
    for connection in connections:
        LOGGER.info(f"Unlocking connected attribute: {connection}...")
        unlock_attr(connection)

    # 3. Delete Attribute
    try:
        cmds.deleteAttr(attribute)
    except RuntimeError as e:
        LOGGER.error(f"RuntimeError deleting {attribute}: {e}")
        # Ensure we re-lock the node before exiting on failure
        if node_lock:
            cmds.lockNode(node, lock=node_lock)
        return False

    # 4. Verify Deletion
    if cmds.objExists(attribute):
        if node_lock:
            cmds.lockNode(node, lock=node_lock)
        LOGGER.warning(
            f'Attribute: {attribute} still exists after deletion attempt.')
        raise AttributeError(f'Unable to delete attribute: {attribute}.')

    # 5. Restore Node Lock
    if node_lock:
        cmds.lockNode(node, lock=node_lock)

    return True


def delete_attributes(maya_node: str,
                      existing_attrs: list[str]) -> list[str]:
    """
    Safely deletes multiple attributes from a given maya_node.
    Args:
        maya_node:
        existing_attrs:

    Returns:
        List of successfully deleted attributes.
    """
    deleted_attributes = []
    for attr in existing_attrs:
        full_attr_path = f"{maya_node}.{attr}"
        LOGGER.info(f"Attempting to delete {full_attr_path}...")

        try:
            if delete_attr(full_attr_path):
                deleted_attributes.append(full_attr_path)
        except AttributeError as e:
            # Catches the specific AttributeError raised by delete_attr
            LOGGER.error(str(e))
    return deleted_attributes


def set_potentially_locked_attribute(node: str, attribute: str, value: Any):
    """
    Allows to set an attribute's value, whether it is locked, or not,
    by unlocking them then sets their lock state back the way they were.
    Args:
        node:
        attribute:
        value:

    Returns:

    """
    full_attr = f"{node}.{attribute}"
    lock = unlock_attr(full_attr)
    set_attribute(node, attribute, value)
    lock_attr(full_attr, lock)


def set_attribute(node: str, attribute: str | NewAttributeSettings,
                  value: Any, lock: bool =False):
    full_attr = Attribute(str(node), attribute)
    previous_lock = unlock_attr(full_attr)

    try:
        if isinstance(value, SideName):
            cmds.setAttr(full_attr, SIDE_TO_COLOR[value])
        elif isinstance(value, str):
            cmds.setAttr(full_attr, value, type=MayaAttributeType.STRING.value)
        elif isinstance(value, om.MMatrix):
            cmds.setAttr(full_attr, *value, type=MayaAttributeType.MATRIX.value)
        elif isinstance(value, (list, tuple)) and len(value) == 16:
            cmds.setAttr(full_attr, *value, type=MayaAttributeType.MATRIX.value)
        else:
            try:
                cmds.setAttr(full_attr, value)
            except (RuntimeError, TypeError):
                cmds.setAttr(full_attr, *value)
    finally:
        cmds.setAttr(full_attr, lock=lock or previous_lock)


def get_node_notes(node: str, attr: str="notes") -> str:
    try:
        return cmds.getAttr(f"{node}.{attr}")
    except ValueError as e:
        LOGGER.debug(f"{e}")
    return ""


def get_attr_variations(item=None, attr=None, time_range=None, time_step=1):
    """
    Get Att Variations.

    function that returns the variation on an attribute's value over time_range
    by time_step (which is set to 1 by default).
    """
    if not time_range:
        LOGGER.warning("Need to specify a time_range.")
        return None

    if not time_step:
        LOGGER.warning("Need to specify a time_step.")
        return None

    if not item:
        LOGGER.warning("Need to specify an item.")
        return None

    if not attr:
        LOGGER.warning("Need to specify an attr.")
        return None

    attribute = f"{item}.{attr}"
    if not cmds.objExists(attribute):
        LOGGER.warning(f"attribute {attribute} does not exist")
        return None

    min_time = time_range[0]
    max_time = time_range[1]

    scaled_min_time = int(min_time * 100)
    scaled_max_time = int(max_time * 100)

    attr_values = []
    for scaled_time in range(scaled_min_time, scaled_max_time):
        LOGGER.debug(f"scaled_time: {scaled_time}")
        time = float(scaled_time) / 100
        LOGGER.debug(f"time: {time}")
        attr_values.append(cmds.getAttr(attribute, time=time))

    max_value = max(attr_values)
    min_value = min(attr_values)
    variation_delta = max_value - min_value

    print(f"within the time range {min_time} - {max_time}, attribute "
          f"{attribute} hax a max variation of {variation_delta}.")

    return variation_delta


def get_typed_value(attribute: str):
    """

    Args:
        attribute:

    Returns:
        A Value wrapped in the appropriate NamedTuple of dataclass format
        from a Maya node attribute
        (e.g. Vector2(float, float) data instead of raw tuple(float, float)).
    """
    attribute_type = get_attribute_type(attribute)
    value = get_attribute_value(attribute)
    if attribute == "side":
        return SideName(value)
    if attribute_type in (MayaAttributeType.SHORT2,
                          MayaAttributeType.LONG2,
                          MayaAttributeType.FLOAT2,
                          MayaAttributeType.DOUBLE2):
        return Vector2(*value)
    elif attribute_type in (MayaAttributeType.SHORT3,
                            MayaAttributeType.LONG3,
                            MayaAttributeType.FLOAT3,
                            MayaAttributeType.DOUBLE3):
        return Vector3(*value)
    return value


def get_attribute_value(attribute: str | Attribute):
    """
    Args:
        attribute:

    Returns:
        Filtered value
    """
    value = cmds.getAttr(str(attribute))
    return filter_fake_list_value(value)


def get_attribute_type(attribute: str) -> AttributeType:
    return AttributeType(cmds.getAttr(attribute, typ=True))


def get_node_attribute_value(node,
                             attribute_name: str | NewAttributeSettings) -> Any:
    """

    Args:
        node: Maya node.
        attribute_name: Maya node attribute name

    Returns:
        Value returned by the attribute. Lists containing 1 tuple (such as
        double3 attributes) will return a filtered version containing only one
        tuple.
    """
    return get_attribute_value(f'{node}.{attribute_name}')


def get_attribute_name(node_attribute):
    return '.'.join(node_attribute.split('.')[1:])


def get_set_attribute_kwargs_from_value_type(value) -> dict:
    """
    Determine the appropriate keyword arguments for setting an attribute
    based on the type of the provided value.

    Args:
        value: The value whose type is to be checked.

    Returns:
        A dictionary containing keyword arguments for setting the attribute.
        If the value is a string, the dictionary will include
        `{'type': 'string'}`.
        Otherwise, it will return an empty dictionary.
    """
    if isinstance(value, str):
        return {'type': 'string'}
    else:
        return {}


def normalize_value(value):
    if isinstance(value, SideName):
        return value.value
    return value


def set_attribute_value(node_attribute_name: str, value: Any):
    """
    Set the value of a node attribute with optional type-specific keyword
    arguments.

    Args:
        node_attribute_name (str): The name of the node attribute to set.
        value (Any): The value to set for the attribute. The type of the value
                     determines additional keyword arguments passed to
                     `cmds.setAttr`.

    Raises:
        ValueError: If `node_attribute_name` is invalid or fails validation.
    """
    if not is_attribute(node_attribute_name):
        raise ValueError('Expected a node_attribute_name containing a ".", '
                         f'got: {node_attribute_name}.')
    kwargs = get_set_attribute_kwargs_from_value_type(value)
    value = normalize_value(value)
    try:
        cmds.setAttr(node_attribute_name, value, **kwargs)
    except RuntimeError:
        cmds.setAttr(node_attribute_name, *value, **kwargs)


def set_joint_radius(maya_joint: str, radius_value: float):
    set_attribute(maya_joint, "radius", radius_value)


def hide_joint_radius_attribute(maya_joint: str):
    """Hide a joint's radius attribute from the channel box."""
    cmds.setAttr(f"{maya_joint}.radius", cb=False)


def set_attr_value_and_dv(attr_name: str, value: float):
    """
    Set both the attribute's value and its default value. Warning: Only
    works for user defined attributes.
    Args:
        attr_name:
        value:

    Returns:

    """
    cmds.setAttr(attr_name, value)
    cmds.addAttr(attr_name, e=True, dv=value)


def copy_attribute_value(source_node: str,
                         destination_node: str,
                         attr_name: str):
    source_attr = f"{source_node}.{attr_name}"
    destination_attr = f"{destination_node}.{attr_name}"
    value = cmds.getAttr(source_attr)
    type = cmds.getAttr(source_attr, type=True)
    kwargs = {}
    if type == "string":
        kwargs = {"type": "string"}
    cmds.setAttr(destination_attr, value, **kwargs)


def copy_attributes_values(source_node: str,
                           destination_node: str,
                           attrs: list[str]):
    for attr_name in attrs:
        copy_attribute_value(source_node, destination_node, attr_name)


def get_existing_attributes(maya_node, attrs_list) -> list[str]:
    """
    Args:
        maya_node: node that should hold queried attributes
        attrs_list: list of attributes that maya_node is expected to have.

    Returns:
        A list of actual existing maya_node attributes from the given
        attrs_list.
    """
    existing_attrs = []
    for attr in attrs_list:
        attr_name = attr.ln
        if cmds.objExists(f"{maya_node}.{attr_name}"):
            existing_attrs.append(attr_name)
    return existing_attrs


def ensure_attribute_exists(node: str, attribute: NewAttributeSettings):
    if not cmds.objExists(f"{node}.{attribute.ln}"):
        add_model_attribute(f'{node}', attribute)


def store_reset_data(item: str, reset_attr_name: str, data: dict):
    """
    Store any reset value in the default value of the custom attributes and
    as a serialized dict in a custom string attribute for other maya defined
    attributes.
    Args:
        item:
        data:
        reset_attr_name:

    Returns:

    """
    user_defined_attributes = cmds.listAttr(item, ud=True)

    filtered_data = {}
    for attribute_name, value in data.items():
        if (user_defined_attributes
                and attribute_name in user_defined_attributes):
            full_attr = f'{item}.{attribute_name}'
            cmds.addAttr(full_attr, e=True, dv=value)
        else:
            attr_short_name = cmds.attributeQuery(attribute_name, node=item,
                                                  shortName=True)
            filtered_data[attr_short_name] = value  # store only short name


    if filtered_data:
        reset_attr_plug = f'{item}.{reset_attr_name}'

        try:
            stored_data = get_stored_reset_attr_data(
                    item, reset_attr_name=reset_attr_name)
        except MissingResetAttributeError:
            add_model_attribute(item, StringAttr(reset_attr_name))
            stored_data = {}

        lock_state = ensure_attribute_is_unlocked(reset_attr_plug)

        if stored_data:
            new_data = stored_data.copy()
            new_data.update(filtered_data)
        else:
            new_data = filtered_data.copy()

        serialized_data = serialize_dict(new_data)

        cmds.setAttr(reset_attr_plug, serialized_data, type="string")

        restore_attribute_lock_state(reset_attr_plug, lock_state)


def get_new_dest_attr(dest_attr: str) -> str:
    """Return a well computed dest_attribute with proper unused index."""
    dest_attr_parts = dest_attr.split('.')
    raw_dest_attr = dest_attr.split('[')[0]
    new_parts = []
    for i, part in enumerate(dest_attr_parts):
        new_part = str(part)
        if i:
            digits = extract_digits(part)
            if digits:
                amnt = len(digits)
                if amnt > 1:
                    # raise RuntimeError(
                    #     'More than one digit has been found in part: {}'
                    #     .format(part))
                    LOGGER.warning('More than one digit has been found in '
                                   f'part: {part}')
                digit = digits[0]

                new_digit = len(cmds.listAttr(raw_dest_attr, multi=True))

                sub_parts = part.split('[')
                new_part = '['.join(
                    [_.replace(str(digit), str(new_digit)) for _ in sub_parts])
        new_parts.append(new_part)
    new_dest_attr = '.'.join(new_parts)
    return new_dest_attr
