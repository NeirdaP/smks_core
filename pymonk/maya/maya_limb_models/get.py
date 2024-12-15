from typing import cast, List

from maya import cmds

from smks_core.logging import LOGGER
from smks_core.maya.pymel.virtual_instances.get import (
    get_virtual_instance, get_virtual_instance_from_name,
    list_virtual_instances)
from smks_core.maya.references.api import is_referenced
from smks_core.pymonk.maya.constants import ID_ATTR, ID_ATTR_TYPE
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.python.object_types import check_type


def get_maya_limb_model(name: str) -> MayaLimbModel:
    return cast(MayaLimbModel, get_virtual_instance(name, MayaLimbModel))


def get_new_or_existing_limb_model(limb_model_name) -> MayaLimbModel:
    LOGGER.info(f'Getting new or existing limb_model...')
    LOGGER.info(f'limb_model_name: {limb_model_name}')
    check_type(limb_model_name, str, 'limb_model_name')
    return get_virtual_instance_from_name(limb_model_name, MayaLimbModel)


def get_limb_models(ignore_referenced: bool=None) -> List[MayaLimbModel]:
    """

    Args:
        ignore_referenced: Set to True to ignore referenced limb models.

    Returns:
        List of limb models
    """
    limb_models = list_virtual_instances(MayaLimbModel, ID_ATTR, ID_ATTR_TYPE)
    LOGGER.info(f'limb_models: {limb_models}')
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
