from typing import Optional

from maya import cmds
from pymel import core as pm
from pymel.core import PyNode, Attribute

from smks_core.src.logging import LOGGER

from smks_core.src.maya.nodes.attributes.attribute_types import StringAttr
from smks_core.src.maya.nodes.attributes.custom_attribute import CustomAttribute
from smks_core.src.maya.nodes.attributes.get.cmds import get_node_attribute_value

from smks_core.src.maya.nodes.attributes.utils import add_model_attribute
from smks_core.src.pymonk.core.limbs.utils import \
    get_build_type_from_limb_label
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import LimbAttribute
from smks_core.src.pymonk.core.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.src.python.object_types import check_type


def get_element_plug_attribute(element: PyNode,
                               plug_name: CustomAttribute) -> Attribute:
    """
    Args:
        model:
        element:
        plug_name:

    Returns:

    """
    check_type(plug_name, CustomAttribute, 'plug_name')

    if isinstance(element, MayaLimbModel):
        # limb = get_maya_limb_from_model(element)
        # plug_attr = limb.attribute.add(plug_name)
        plug_attr = add_model_attribute(f'{element}', plug_name)
    else:
        element_locked = pm.lockNode(element, q=True, lock=True)
        if True in element_locked:
            pm.lockNode(element, lock=False)
        plug_attr = add_model_attribute(f'{element}', plug_name)
        if True in element_locked:
            pm.lockNode(element, lock=True)
    return plug_attr


def _add_build_type_attribute_from_other_type(
        limb_model: MayaLimbModel) -> Optional[Attribute]:
    """
    Add missing build_type attribute based on otherType
    Args:
        limb_model: maya limb model node to add the attribute on.

    Returns:

    """
    model_attribute = LimbAttribute.BUILD_TYPE
    other_type_attr_name = f'{limb_model}.otherType'
    build_type_attr_name = f'{limb_model}.{model_attribute}'
    if cmds.objExists(build_type_attr_name):
        LOGGER.warning(f'{build_type_attr_name} already exists.')
        return None

    limb_label = cmds.getAttr(other_type_attr_name)

    build_type = get_build_type_from_limb_label(limb_label)
    build_type_custom_attribute = StringAttr(LimbAttribute.BUILD_TYPE,
                                             dv=build_type, lock=True)
    new_attr = add_model_attribute(f'{limb_model}',
                                   build_type_custom_attribute)

    LOGGER.info(f'Added {new_attr} with value: {new_attr.get()}')
    return new_attr


def matches_namespace(limb_model: MayaLimbModel,
                      sought_namespace: str) -> bool:
    LOGGER.info(f'sought_namespace: {sought_namespace}')
    if sought_namespace is None:
        return True
    name_parts = limb_model.split(':')
    namespaces = name_parts[:-1]
    namespace = ':'.join(namespaces)
    result = namespace == sought_namespace
    if result:
        LOGGER.info(f'{limb_model} matches sought_namespace: '
                    f'{sought_namespace}')
    return result


def matches_label(limb_model: MayaLimbModel, sought_label: str) -> bool:
    if sought_label is None:
        return True
    label = cmds.getAttr(f'{limb_model}.{LimbAttribute.OTHER_TYPE}')
    result = label == sought_label
    if result:
        LOGGER.info(f'{limb_model} matches sought_label: {sought_label}')
    return result


def matches_build_type(limb_model: MayaLimbModel,
                       sought_build_type: str) -> bool:
    if sought_build_type is None:
        return True
    build_type = cmds.getAttr(f'{limb_model}.{LimbAttribute.BUILD_TYPE}')
    result = build_type == sought_build_type
    if result:
        LOGGER.info(f'{limb_model} matches sought_build_type: '
                    f'{sought_build_type}')
    return result


def check_valid_increment(increment: int):
    check_type(increment, int)
    if not increment >= 0:
        raise ValueError('Increment should be superior or equal to 0, '
                         f'got: {increment}.')


def matches_side(limb_model: MayaLimbModel, sought_side: str) -> bool:
    if sought_side is None:
        result = True
    else:
        side = cmds.getAttr(f'{limb_model}.{LimbAttribute.SIDE}',
                            asString=True)  # enum specific argument
        result = side.lower() == sought_side.lower()

    # LOGGER.info(f'limb_model: {limb_model}, matches sought_side: '
    #             f'{sought_side}: {result}')
    if result:
        LOGGER.info(f'{limb_model} matches sought_side: {sought_side}')
    return result


def matches_increment(limb_model: MayaLimbModel, sought_increment: int) -> bool:
    LOGGER.info(f'sought_increment: {sought_increment}')
    if sought_increment is None:
        result = True
    else:
        check_type(sought_increment, int)
        increment = cmds.getAttr(f'{limb_model}.{LimbAttribute.INCREMENT}')
        result = increment == sought_increment

    if result:
        LOGGER.info(f'{limb_model} matches sought_increment:'
                    f' {sought_increment}')
    return result


def get_build_type_from_limb_model(limb_model: MayaLimbModel) -> str:
    return cmds.getAttr(f'{limb_model}.{LimbAttribute.BUILD_TYPE}')


def get_limb_label_from_limb_model(limb_model: MayaLimbModel) -> str:
    return cmds.getAttr(f'{limb_model}.{LimbAttribute.OTHER_TYPE}')


def get_side_from_limb_model(limb_model: MayaLimbModel) -> str:
    return limb_model.get_side_name()


def get_limb_model_length(limb_model: MayaLimbModel):
    return get_node_attribute_value(limb_model, LimbAttribute.LENGTH)


def get_limb_model_direction(limb_model: MayaLimbModel):
    return get_node_attribute_value(limb_model, LimbAttribute.DIRECTION)


def check_attribute_name(attribute_name: CustomAttribute):
    """
    Args:
        attribute_name: custom attribute

    Raises:
        ValueError: if attribute_name is empty.
        TypeError: if attribute_name is not of type CustomAttribute
    """
    if not attribute_name:
        raise ValueError(f'Expected an attribute_name, got {attribute_name}.')
    check_type(attribute_name, CustomAttribute, 'attribute_name')
