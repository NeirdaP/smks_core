# Standard Libraries
from typing import Any

# Maya
from maya import cmds
import maya.api.OpenMaya as om


# Core - Utils
from smks_core.src.smks_utils.linguistics import SideName
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.maths import Vector2, Vector3
from smks_core.src.smks_utils.python import check_type

# Core - Maya
from smks_core.src.maya.core.maths_utils import filter_fake_list_value
from smks_core.src.maya.core.nodes.lock_utils import (restore_node_lock_state,
                                                      ensure_node_is_unlocked)

# Local
from .add import add_attr
from .attribute_types import StringAttr
from .enums import MayaAttributeType
from .validator_utils import check_attribute, is_attribute
from .new_attribute_settings import NewAttributeSettings
from .lock_utils import unlock_attr, lock_attr


def delete_attr(attribute: str) -> bool:
    """

    Args:
        attribute:

    Returns:

    """
    check_attribute(attribute)

    node = attribute.split('.')[0]
    node_lock = cmds.lockNode(node, q=True, lock=True)[0]
    cmds.lockNode(node, lock=False)
    cmds.setAttr(attribute, lock=False)

    cmds.deleteAttr(attribute)
    if cmds.objExists(attribute):
        LOGGER.warning(f'attribute: {attribute} still exists.')
        raise AttributeError(f'Unable to delete attribute: {attribute}.')
    if node_lock:
        cmds.lockNode(node, lock=node_lock)
    return True


def disconnect_potentially_locked_attrs(source, destination):
    """
    Allows to disconnect attributes, whether they are locked, or not,
    by unlocking them then sets their lock state back the way they were.
    Args:
        source:
        destination:

    Returns:

    """
    source_lock = unlock_attr(source)
    destination_lock = unlock_attr(destination)

    cmds.disconnectAttr(source, destination)

    lock_attr(source, source_lock)
    lock_attr(destination, destination_lock)


def set_potentially_locked_attribute(attribute: str, value: Any):
    """
    Allows to set an attribute's value, whether it is locked, or not,
    by unlocking them then sets their lock state back the way they were.
    Args:
        attribute:
        value:

    Returns:

    """
    lock = unlock_attr(attribute)
    cmds.setAttr(attribute, value)
    lock_attr(attribute, lock)


def validate_model_attribute(model_attribute: NewAttributeSettings):
    """
    Args:
        model_attribute: model_attribute to validate.

    Raises:
        TypeError: if model_attribute is not of type CustomAttribute
    """
    check_type(model_attribute, NewAttributeSettings, 'model_attribute')


def get_enum_sequence(node, attribute):
    return cmds.attributeQuery(attribute, node=node, listEnum=True)[0]


def reorder_enum_attr(node, attr, new_enum_order):
    full_attr = f"{node}.{attr}"

    # Get existing connections
    connections = cmds.listConnections(full_attr, plugs=True,
                                       connections=True) or []

    # Get existing value
    current_value = cmds.getAttr(full_attr)

    # Delete existing attribute
    cmds.deleteAttr(full_attr)

    # Create new enum attribute
    cmds.addAttr(node, ln=attr, at="enum", en=":".join(new_enum_order),
                 k=True)

    # Restore previous value (matching index)
    if current_value < len(new_enum_order):
        cmds.setAttr(full_attr, current_value)

    # Restore previous connections
    for i in range(0, len(connections), 2):
        src, dest = connections[i], connections[i + 1]
        try:
            cmds.connectAttr(src, dest)
        except:
            pass  # In case of broken connections


def set_attribute(node: str, attribute: str, value: Any):
    try:
        cmds.setAttr(f"{node}.{attribute}", value)
    except RuntimeError:
        cmds.setAttr(f"{node}.{attribute}", *value)


def get_node_notes(node: str, attr: str="notes") -> str:
    try:
        return cmds.getAttr(f"{node}.{attr}")
    except ValueError as e:
        LOGGER.warning(f"{e}")
    return ""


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


def store_data_as_string_attr(maya_node: str, data: str,
                              custom_attribute: StringAttr):
    """
    Add a custom attribute and sets its value, assuming it's a string Attr
    Args:
        maya_node:
        data: string data to store as an attribute value
        custom_attribute: StringAttr instance
    """
    data_attr = f'{maya_node}.{custom_attribute}'
    if not cmds.objExists(data_attr):
        data_attr = add_model_attribute(maya_node, custom_attribute)
    cmds.setAttr(data_attr, str(data), type='string')


def normalize_attribute_name(attribute_settings: NewAttributeSettings):
    if isinstance(attribute_settings, NewAttributeSettings):
        return attribute_settings.ln
    else:
        return str(attribute_settings)


def attribute_exists(plug_string: str):
    """
    Fast attribute existence check using Maya API 2.0
    Supports full plug paths like:
        pCube1.translateX
        pCube1.attr[0]
        pCube1.compound.child
    """

    # if '.' not in attr_name:
    #     return False  # must include object and attribute, like "pCube1.translateX"
    #
    # obj, attr = attr_name.split('.', 1)
    # return cmds.attributeQuery(attr, node=obj, exists=True)
    LOGGER.info(f"{plug_string=}, type: {type(plug_string)}")
    try:
        selection = om.MSelectionList()
        selection.add(plug_string)
        selection.getPlug(0)
        return True
    except (RuntimeError, TypeError):
        return False


def normalize_attribute(attribute: str | NewAttributeSettings) -> str:
    if isinstance(attribute, NewAttributeSettings):
        return attribute.ln

    if isinstance(attribute, str):
        return attribute

    raise TypeError(f"Expected either str or NewAttributeSettings, got: "
                    f"{attribute} of type: {type(attribute)}.")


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


def get_attribute_value(attribute: str):
    """
    Args:
        attribute:

    Returns:
        Filtered value
    """
    value = cmds.getAttr(attribute)
    return filter_fake_list_value(value)


def get_attribute_type(attribute: str) -> MayaAttributeType:
    return MayaAttributeType(cmds.getAttr(attribute, typ=True))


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
    LOGGER.info(f"Setting {node_attribute_name=}'s value to: {value}")
    try:
        cmds.setAttr(node_attribute_name, value, **kwargs)
    except RuntimeError:
        cmds.setAttr(node_attribute_name, *value, **kwargs)


def set_joint_radius(maya_joint: str, radius_value):
    check_type(radius_value, float, 'radius_value')
    cmds.setAttr(f'{maya_joint}.radius', radius_value)


def set_attr_value_and_dv(attr_name: str, value: float):
    """
    Set both the attribute's value and its default value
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
