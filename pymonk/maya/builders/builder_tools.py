from typing import List, Any

from maya import cmds

from smks_core.logging import LOGGER
from smks_core.maya.nodes.attributes.attribute_types import DoubleAttr
from smks_core.maya.nodes.attributes.connections import (
    get_connected_elements, get_output_connections_from_attribute)
from smks_core.maya.nodes.attributes.tools import (
    disconnect_potentially_locked_attrs, check_attribute)
from smks_core.maya.nodes.tools import add_model_attribute
from smks_core.maya.pymel.virtual_instances.get import (
    get_virtual_instance_from_name)
from smks_core.maya.references.api import (is_referenced,
                                           unparent_referenced_relatives)
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model_tools import (
    is_limb_model, get_non_limb_model_elements)


def get_maya_limb_model_from_name(name):
    return get_virtual_instance_from_name(name, MayaLimbModel)


def disconnect_connected_elements(attribute: str) -> List[str]:
    """
    Disconnect nodes that are connected to a limb_model attribute.
    Args:
        attribute: name of the limb_model attribute.

    Returns:

    """
    try:
        check_attribute(attribute)
    except AttributeError as e:
        return []

    connected_elements = get_connected_elements(attribute)
    output_connections = get_output_connections_from_attribute(attribute)
    connected_elements = []
    for source, destination in output_connections:
        source_node, attribute_name = source.split('.')
        source_limb_model = unlock_and_return_if_limb_model(source_node)

        dest_node, attribute_name = destination.split('.')
        dest_limb_model = unlock_and_return_if_limb_model(dest_node)

        disconnect_potentially_locked_attrs(source, destination)

        # re-lock limb models.
        [cmds.lockNode(limb_model, lock=False)
         for limb_model in (source_limb_model, dest_limb_model) if limb_model]

        connected_elements.append(dest_node)
    return connected_elements


def unlock_and_return_if_limb_model(element: Any):
    """
    Unlock element if it is a limb_model and return it.
    Args:
        element:

    Returns:
        element if it is a limb_model, or None.

    """
    if is_limb_model(element):
        cmds.lockNode(element, lock=False)
        return element
    return None


def delete_elements_by_name(elements_names: List[str]):
    if not elements_names:
        return 0

    non_limb_model_elements = get_non_limb_model_elements(elements_names)

    # make sure that no referenced node are children of the elements to be
    # deleted.
    elements_to_delete = []
    for element in non_limb_model_elements:
        if is_referenced(element):
            LOGGER.warning(f'element: {element} is referenced and will be '
                           f'ignored.')
            continue

        # make sure the none of the elements to delete have referenced
        # relatives that might prevent from deleting them.
        unparent_referenced_relatives(element)

        elements_to_delete.append(element)

    if elements_to_delete:
        # unlock all descendant nodes
        all_descendants = cmds.listRelatives(elements_to_delete,
                                              fullPath=True, ad=True) or []
        if all_descendants:
            cmds.lockNode(all_descendants, lock=False)
        cmds.lockNode(elements_to_delete, lock=False)

        # safely delete elements and all of their children.
        cmds.delete(elements_to_delete)


def get_auto_orient_weight_attr(attr_holder, ln, dv=0.3):
    attr_model = DoubleAttr(f'{ln}_auto_orient', min_value=0, max_value=1,
                            dv=dv, keyable=True)
    blend_attr = add_model_attribute(f'{attr_holder}', attr_model)
    return blend_attr
