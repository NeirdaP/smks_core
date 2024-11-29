from typing import List, Optional

from maya import cmds
from pymel.core import Attribute, PyNode

from smks_core.logging import LOGGER
from smks_core.maya.nodes.attributes.add import add_attr
from smks_core.maya.nodes.attributes.attribute_types import StringAttr
from smks_core.maya.nodes.attributes.custom_attribute import CustomAttribute
from smks_core.maya.nodes.tools import ensure_node_is_unlocked, restore_lock_state
from smks_core.maya.pymel.virtual_instances.get import list_virtual_instances
from smks_core.maya.references.api import is_referenced
from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import \
    AttributeRegistry as Ar

from smks_core.pymonk.assets.maya.limbs.models.constants import (ID_ATTR,
                                                                 ID_ATTR_TYPE,
                                                                 ID_TYPE)
from smks_core.pymonk.assets.maya.limbs.models.maya_limb_model import (
    MayaLimbModel)
from smks_core.pymonk.assets.maya.limbs.tools import (
    get_build_type_from_limb_label)
from smks_core.python.object_types import check_type


def list_limb_models():
    """
    Returns:
        list of all MayaLimbModel instances in the scene.
    """
    return list_virtual_instances(MayaLimbModel, ID_ATTR, ID_ATTR_TYPE)


def get_limb_models(ignore_referenced: bool=False) -> list:
    """

    Args:
        ignore_referenced: Set to True to ignore referenced limb models.

    Returns:
        List of limb models
    """
    limb_models = list_limb_models()
    if ignore_referenced:
        # return [_ for _ in limb_models if not cls.is_referenced(_)]
        return [_ for _ in limb_models if not is_referenced(f'{_}')]
    return limb_models


def is_limb_model(node_name: str):
    """
    Args:
        node_name: name of the node to identify as a limb models.

    Returns:
        True is given node is a MayaLimbModel and False otherwise.
    """
    if not cmds.objExists(node_name):
        raise NameError(f'Maya node {node_name} doest not exist.')
    attr = f'{node_name}.{ID_ATTR}'

    try:
        if cmds.getAttr(attr, type=True) == ID_ATTR_TYPE:
            return True
        else:
            return False
    except ValueError as e:
        return False


def get_limb_model_children(limb_model_name: str) -> List[str]:
    """
    Args:
        limb_model_name: Name of the limb_model to get children from.

    Returns:
        List of children limb_model names.
    """
    return cmds.listRelatives(limb_model_name, type=ID_TYPE,
                               children=True) or []


def validate_model_attribute(model_attribute: CustomAttribute):
    """
    Args:
        model_attribute: model_attribute to validate.

    Raises:
        TypeError: if model_attribute is not of type CustomAttribute
    """
    check_type(model_attribute, CustomAttribute, 'model_attribute')


def add_model_attribute(item_name: str,
                        model_attribute: CustomAttribute) -> Attribute:
    """
    Add a new attribute to item and set its default value.
    Args:
        item_name:
        model_attribute:

    Returns:
        newly created Pymel attribute.
    """
    validate_model_attribute(model_attribute)
    lock_state = ensure_node_is_unlocked(item_name)

    attr_type = model_attribute.attribute_type
    assert attr_type, f'Expected an attr_type, got: {attr_type}.'
    attr_name = str(model_attribute)
    kwargs = model_attribute.get_kwargs()
    pymel_item = PyNode(item_name)
    new_attr = add_attr(pymel_item, attr_type, attr_name, **kwargs)

    # apply lock state (default is False)
    new_attr.set(lock=model_attribute.lock)

    restore_lock_state(item_name, lock_state)

    return new_attr


def add_build_type_attribute_from_other_type(
        limb_model: MayaLimbModel) -> Optional[Attribute]:
    """
    Add missing build_type attribute based on otherType
    Args:
        limb_model: maya limb model node to add the attribute on.

    Returns:

    """
    model_attribute = Ar.BUILD_TYPE
    other_type_attr_name = f'{limb_model}.otherType'
    build_type_attr_name = f'{limb_model}.{model_attribute}'
    if cmds.objExists(build_type_attr_name):
        LOGGER.warning(f'{build_type_attr_name} already exists.')
        return None

    limb_label = cmds.getAttr(other_type_attr_name)

    build_type = get_build_type_from_limb_label(limb_label)
    build_type_custom_attribute = StringAttr(Ar.BUILD_TYPE, dv=build_type,
                                             lock=True)
    new_attr = add_model_attribute(f'{limb_model}', build_type_custom_attribute)

    LOGGER.info(f'Added {new_attr} with value: {new_attr.get()}')
    return new_attr


def update_all_limb_models_with_build_type_attribute() -> int:
    """
    Get all non referenced limb_models from the scene and add a build_type
    attribute to them.
    Returns:
        Amount of limb_models updated.
    """
    limb_models = get_limb_models(ignore_referenced=True)
    for limb_model in limb_models:
        add_build_type_attribute_from_other_type(limb_model)
    return len(limb_models)


def get_non_limb_model_elements(elements_names: List[str]) -> List[str]:
    """
    Verify that no limb_model is among the element_names.
    If any, parent them to the world and remove them from the list of
    elements to delete.
    Args:
        elements_names:

    Returns:
        list of safely deletable nodes excluding limb_models.

    """
    return [_ for _ in elements_names if not is_limb_model(_)]


def root_model_is_valid(limb):
    assert limb.root.model == 'root_limb', (f'Expected limb.root equal to: '
                                            f'\'root_limb\', got: {limb.root}.')
