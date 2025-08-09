from smks_core.src.maya.pymel.virtual_instances.create import (
    create_new_unique_virtual_instance)
from smks_core.src.maya.pymel.virtual_instances.custom import (
    register_virtual_class)
from smks_core.src.maya.rigging.model_loc._main import ModelLoc


@register_virtual_class(ModelLoc)
def create_new_model_loc(name):
    """
    Create a new ModelLoc Pymel instance using
    create_new_unique_virtual_instance() function.
    This function needs to be decorated with register_virtual_class decorator.
    :return: new ModelLoc instance
    :rtype: ModelLoc
    """
    return create_new_unique_virtual_instance(name, ModelLoc)
