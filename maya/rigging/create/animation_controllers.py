from smks_core.maya.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.maya.rigging.constants import (DEFAULT_SCALE, DEFAULT_AIM_AXIS,
                                              DEFAULT_TRANSFORM_TYPE,
                                              DEFAULT_CONTROLLER)
from smks_core.maya.rigging.create.abstract import dag_node
from smks_core.maya.rigging.create.config import DefaultNames
from smks_core.maya.rigging.elements import RigElements

from smks_core.maya.xforms.constants import IDENTITY
from smks_core.maya.xforms.enums import MayaXform


def create_preset_curve(core_name='new_preset_curve#',
                        matrix=IDENTITY,
                        naming_convention=DEFAULT_NAMING_CONVENTION,
                        parent=None, side=None, extra_part='',
                        scale=DEFAULT_SCALE,
                        shape_direction=DEFAULT_AIM_AXIS,
                        shape_preset=DEFAULT_CONTROLLER,
                        transform_type=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new nurbsCurve item
    """
    _rig_element = RigElements.NURBS_CURVE
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=_rig_element, side=side,
                                      extra_part=extra_part)
    transform_type = transform_type if transform_type else MayaXform.TRANSFORM
    return dag_node(name=name, parent=parent, shape_type=_rig_element,
                    matrix=matrix, scale=scale,
                    shape_direction=shape_direction,
                    shape_preset=shape_preset, transform_type=transform_type)


def create_controller(core_name=DefaultNames.CONTROLLER, matrix=IDENTITY,
                      naming_convention=DEFAULT_NAMING_CONVENTION, parent=None,
                      side=None, extra_part='', scale=DEFAULT_SCALE,
                      shape_direction=DEFAULT_AIM_AXIS,
                      shape_preset=DEFAULT_CONTROLLER, line_width=-1,
                      transform_type=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new controller item
    """
    _rig_element = RigElements.CONTROLLER
    shape_type = RigElements.shape_type(_rig_element)
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=_rig_element, side=side,
                                      extra_part=extra_part)
    transform_type = transform_type if transform_type else (
        RigElements.transform_type(_rig_element))
    new_controller = dag_node(name=name, parent=parent,
                              shape_type=shape_type, matrix=matrix,
                              scale=scale, shape_direction=shape_direction,
                              shape_preset=shape_preset,
                              transform_type=transform_type,
                              line_width=line_width)
    return new_controller


def create_sys_controller(core_name='new_sys_controller#', matrix=IDENTITY,
                          naming_convention=DEFAULT_NAMING_CONVENTION,
                          parent=None, side=None, extra_part='',
                          scale=DEFAULT_SCALE,
                          shape_direction=DEFAULT_AIM_AXIS,
                          shape_preset=DEFAULT_CONTROLLER, line_width=-1,
                          transform_type=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new controller item
    """
    _rig_element = RigElements.SYS_CONTROLLER
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=_rig_element, side=side,
                                      extra_part=extra_part)
    shape_type = RigElements.shape_type(_rig_element)
    transform_type = transform_type if transform_type else (
        RigElements.transform_type(_rig_element))
    new_controller = dag_node(name=name, parent=parent,
                                       shape_type=shape_type, matrix=matrix,
                                       scale=scale,
                                       shape_direction=shape_direction,
                                       shape_preset=shape_preset,
                                       transform_type=transform_type,
                                       line_width=line_width)
    return new_controller
