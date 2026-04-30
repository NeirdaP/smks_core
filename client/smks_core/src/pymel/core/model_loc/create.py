from smks_core.src.pymel.core.virtual_instances import (
    register_virtual_class, create_new_unique_virtual_instance)

# Local Relative Imports
from ._main import ModelLoc
from .constants import ID_ATTR, ID_ATTR_TYPE


@register_virtual_class(ModelLoc)
def create_new_model_loc(name):
    """
    Create a new ModelLoc Pymel instance using
    create_new_unique_virtual_instance() function.
    This function needs to be decorated with register_virtual_class decorator.
    :return: new ModelLoc instance
    :rtype: ModelLoc
    """
    return create_new_unique_virtual_instance(name, ModelLoc,
                                              id_attr=ID_ATTR,
                                              id_attr_type=ID_ATTR_TYPE)
