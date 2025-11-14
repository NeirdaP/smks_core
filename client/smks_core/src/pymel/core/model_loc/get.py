
# Pymel - Virtual Instances
from smks_core.src.pymel.core.virtual_instances import (register_virtual_class,
                                                        list_virtual_instances)


# Local
from ._main import ModelLoc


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
