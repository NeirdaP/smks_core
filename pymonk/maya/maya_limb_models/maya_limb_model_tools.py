from typing import List, Optional

from maya import cmds
from pymel.core import Attribute

from smks_core.logging import LOGGER
from smks_core.maya.nodes.attributes.attribute_types import StringAttr
from smks_core.maya.nodes.tools import (add_model_attribute)
from smks_core.maya.pymel.virtual_instances.get import list_virtual_instances
from smks_core.maya.references.api import is_referenced
from smks_core.pymonk.maya.attribute_registry import AttributeRegistry

from smks_core.pymonk.maya.constants import ID_ATTR, ID_ATTR_TYPE, ID_TYPE
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model import MayaLimbModel
from smks_core.pymonk.limbs.tools import get_build_type_from_limb_label


def list_limb_models() -> List[MayaLimbModel]:
    """
    Returns:
        list of all MayaLimbModel instances in the scene.
    """
    return list_virtual_instances(MayaLimbModel, ID_ATTR, ID_ATTR_TYPE)


def get_limb_models(ignore_referenced: bool=False) -> List[MayaLimbModel]:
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


def add_build_type_attribute_from_other_type(
        limb_model: MayaLimbModel) -> Optional[Attribute]:
    """
    Add missing build_type attribute based on otherType
    Args:
        limb_model: maya limb model node to add the attribute on.

    Returns:

    """
    model_attribute = AttributeRegistry.BUILD_TYPE
    other_type_attr_name = f'{limb_model}.otherType'
    build_type_attr_name = f'{limb_model}.{model_attribute}'
    if cmds.objExists(build_type_attr_name):
        LOGGER.warning(f'{build_type_attr_name} already exists.')
        return None

    limb_label = cmds.getAttr(other_type_attr_name)

    build_type = get_build_type_from_limb_label(limb_label)
    build_type_custom_attribute = StringAttr(AttributeRegistry.BUILD_TYPE,
                                             dv=build_type, lock=True)
    new_attr = add_model_attribute(f'{limb_model}',
                                   build_type_custom_attribute)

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


def root_model_is_valid(limb_model: MayaLimbModel):
    assert f'{limb_model}' == 'root_limb', (
        f'Expected limb.root equal to: \'root_limb\', got: {limb_model.root}.')
