from maya import cmds
from pymel.core import Attribute

from smks_core.maya.attributes.add import add_attr
from smks_core.maya.pymel.virtual_instances.get import list_virtual_instances

from smks_core.pymonk.assets.maya.limbs.models.constants import (ID_ATTR,
                                                                 ID_ATTR_TYPE)
from smks_core.pymonk.assets.maya.limbs.models.maya_limb_model import (
    MayaLimbModel)
from smks_core.maya.attributes.custom_attribute import \
    CustomAttribute

from smks_core.python.time import measure_elapsed_time


@measure_elapsed_time
def list_limb_models():
    """
    Returns:
        list of all MayaLimbModel instances in the scene.
    """
    return list_virtual_instances(MayaLimbModel, ID_ATTR, ID_ATTR_TYPE)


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


def validate_model_attribute(model_attribute: CustomAttribute):
    if not isinstance(model_attribute, CustomAttribute):
        raise TypeError(f'Expected an AttributeModel, got: '
                        f'{model_attribute} '
                        f'(type: {type(model_attribute)}).')

def add_model_attribute(item, model_attribute: CustomAttribute) -> Attribute:
    """
    Add a new attribute to item and set its default value.
    Args:
        item:
        model_attribute:

    Returns:
        newly created Pymel attribute.
    """
    validate_model_attribute(model_attribute)

    attr_type = model_attribute.attribute_type
    assert attr_type, f'Expected an attr_type, got: {attr_type}.'
    attr_name = str(model_attribute)
    kwargs = model_attribute.get_kwargs()
    new_attr = add_attr(item, attr_type, attr_name, **kwargs)
    return new_attr