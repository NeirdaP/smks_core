from smks_core.src.maya.pymel.virtual_instances.custom import (
    register_virtual_class)
from smks_core.src.maya.pymel.virtual_instances.get import \
    list_virtual_instances
from smks_core.src.maya.rigging.model_loc._main import ModelLoc


@register_virtual_class(ModelLoc)
def list_model_locs():
    """
    List all existing instances of ModelLoc in the scene.
    This function needs to be decorated with register_virtual_class decorator.
    :return: All instances of ModelLoc in the scene.
    :rtype: list
    """
    return list_virtual_instances(ModelLoc, id_attr='model_loc',
                                  id_attr_type='bool')
