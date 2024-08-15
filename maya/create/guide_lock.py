from smks_core.maya.naming_conventions.constants import DEFAULT_NAMING_CONVENTION
from smks_core.maya.nodes.create.dag import dag_node
from smks_core.maya.nodes.create.elements import RigElements
from smks_core.maya.nodes.xforms.constants import MAYA_IDENTITY
from smks_core.maya.rigging.constants import (DEFAULT_SCALE, DEFAULT_AIM_AXIS,
                                              DEFAULT_CONTROLLER,
                                              DEFAULT_TRANSFORM_TYPE)


def create_guide_lock(core_name='new_guide_lock#', matrix=MAYA_IDENTITY,
                      naming_convention=DEFAULT_NAMING_CONVENTION, parent=None,
                      side=None, extra_part='', scale=DEFAULT_SCALE,
                      shape_direction=DEFAULT_AIM_AXIS,
                      shape_preset=DEFAULT_CONTROLLER, line_width=-1,
                      transform_type=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new controller item
    """
    _rig_element = RigElements.GUIDE_LOCK
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=_rig_element, side=side,
                                      extra_part=extra_part)
    shape_type = RigElements.shape_type(_rig_element)
    transform_type = transform_type if transform_type else (
        RigElements.transform_type(_rig_element))
    new_controller = dag_node(name=name, parent=parent, shape_type=shape_type,
                              matrix=matrix, scale=scale,
                              shape_direction=shape_direction,
                              shape_preset=shape_preset,
                              transform_type=transform_type,
                              line_width=line_width)
    return new_controller
