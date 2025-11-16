from smks_core.src.maya.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.src.maya.rigging.facial.create import SIDED
from smks_core.src.pymel.core.virtual_instances import (
    register_virtual_class, create_new_unique_virtual_instance)
from smks_core.src.smks_utils.logging import LOGGER

# Local Relative Imports
from ._main import ModelLoc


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


def model_locs(
        hierarchy_list, parent=None,
        naming_convention=DEFAULT_NAMING_CONVENTION):
    for part, children in hierarchy_list:
        side = SIDED.get(part)
        LOGGER.info('side: {}'.format(side))
        part_name = naming_convention.get_name(
            core_name=part, side=side, item_type='model_loc')
        LOGGER.info('part_name: {}'.format(part_name))
        new_part = create_new_model_loc(part_name)
        if children:
            base_joints(children, parent=new_part)
    if parent is None:
        return new_part
