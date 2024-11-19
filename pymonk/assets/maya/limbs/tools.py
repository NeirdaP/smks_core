from typing import Optional

from maya import cmds
from pymel.core import Attribute

from smks_core.logging import LOGGER
from smks_core.maya.attributes.attribute_types import StringAttr
from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import (
    AttributeRegistry as Ar)
from smks_core.pymonk.assets.maya.limbs.models.maya_limb_model import (
    MayaLimbModel)
from smks_core.pymonk.assets.maya.limbs.models.tools import add_model_attribute
from smks_core.pymonk.assets.maya.limbs.settings.tools import (
    is_custom_build_type, get_limb_settings_names)


def validate_limb_label(limb_label):
    if '.' in limb_label:
        raise ValueError(f'Expected a limb_label like arm, spine or belt, '
                         f'got: {limb_label}.')

def validate_build_type(build_type: str):
    if build_type not in get_limb_settings_names():
        raise ValueError(f'Expected a valid build_type, got: {build_type}.')


def get_build_type_from_limb_label(limb_label: str) -> str:
    """
    Args:
        limb_label: 'arm', 'spine', 'whatever'

    Returns:
        limb_label if it matches a body or facial limb_type, or return custom:
        e.g.: 'arm' > 'arm', 'spine' > 'spine', 'belt' > 'custom'

    """
    validate_limb_label(limb_label)
    is_custom = is_custom_build_type(limb_label)
    LOGGER.info(f'is_custom: {is_custom}')
    if is_custom:
        build_type = 'custom'
    else:
        build_type = limb_label
    LOGGER.info(f'result: {build_type}')
    validate_build_type(build_type)
    return build_type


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
