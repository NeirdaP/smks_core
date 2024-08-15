from smks_core.maya.naming_conventions.constants import DEFAULT_NAMING_CONVENTION
from smks_core.maya.nodes.create.dag import dag_node
from smks_core.maya.nodes.create.elements import RigElements
from smks_core.maya.nodes.xforms.constants import MAYA_IDENTITY
from smks_core.maya.rigging.constants import (DEFAULT_SCALE, DEFAULT_AIM_AXIS,
                                              DEFAULT_FRAME,
                                              DEFAULT_TRANSFORM_TYPE)


def create_frame(
        core_name='new_controller#', matrix=MAYA_IDENTITY,
        naming_convention=DEFAULT_NAMING_CONVENTION, parent=None, side=None,
        extra_part='', scale=DEFAULT_SCALE, shape_direction=DEFAULT_AIM_AXIS,
        shape_preset=DEFAULT_FRAME, transform_type=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new controller item
    """
    _rig_element = RigElements.FRAME
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=_rig_element, side=side,
                                      extra_part=extra_part)
    transform_type = transform_type if transform_type else (
        RigElements.transform_type(_rig_element))
    shape_type = RigElements.shape_type(_rig_element)
    new_controller = dag_node(name=name, parent=parent,
                                       shape_type=shape_type,
                                       matrix=matrix, scale=scale,
                                       shape_direction=shape_direction,
                                       shape_preset=shape_preset,
                                       transform_type=transform_type)
    return new_controller
