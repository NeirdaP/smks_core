from smks_core.maya.naming_conventions.constants import DEFAULT_NAMING_CONVENTION
from smks_core.maya.nodes.create.dag import dag_node
from smks_core.maya.nodes.create.elements import RigElement


def create_locator(core_name='new_locator#', matrix=None,
                   naming_convention=None, parent=None, extra_part='',
                   scale=None, side=None, transform_type=None):
    """
    Return a new locator item
    """
    if naming_convention is None:
        naming_convention = DEFAULT_NAMING_CONVENTION

    _rig_element = RigElement.LOCATOR
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=_rig_element, side=side,
                                      extra_part=extra_part)
    transform_type = transform_type if transform_type else (
        RigElement.transform_type(_rig_element))
    shape_type = RigElement.shape_type(_rig_element)
    return dag_node(name=name, parent=parent, shape_type=shape_type,
                    matrix=matrix, scale=scale, transform_type=transform_type)
