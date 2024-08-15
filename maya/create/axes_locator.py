from smks_core.maya.naming_conventions.constants import DEFAULT_NAMING_CONVENTION
from smks_core.maya.nodes.create.dag import dag_node, create_axes_locator_shape
from smks_core.maya.nodes.create.elements import RigElements
from smks_core.maya.nodes.xforms.constants import MAYA_IDENTITY
from smks_core.maya.rigging.constants import (DEFAULT_SCALE,
                                              DEFAULT_TRANSFORM_TYPE)


def create_axes_locator(core_name='new_tri_locator#', matrix=MAYA_IDENTITY,
                        naming_convention=DEFAULT_NAMING_CONVENTION,
                        parent=None, scale=DEFAULT_SCALE, side=None,
                        transform_type=DEFAULT_TRANSFORM_TYPE):
    _rig_element = RigElements.LOCATOR
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=_rig_element, side=side)
    _transform = dag_node( name=name, matrix=matrix, parent=parent,
                           scale=scale,
                           transform_type=transform_type if transform_type
                           else RigElements.transform_type(
                                   _rig_element))
    create_axes_locator_shape(_transform)
    return _transform
