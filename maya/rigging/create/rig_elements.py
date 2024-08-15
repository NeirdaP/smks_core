from smks_core.maya.naming_conventions.constants import DEFAULT_NAMING_CONVENTION

from smks_core.maya.nodes.enums import MayaNodeType

from smks_core.maya.rigging.constants import (DEFAULT_SCALE, DEFAULT_AIM_AXIS,
                                              DEFAULT_TRANSFORM_TYPE,
                                              DEFAULT_CONTROLLER)
from smks_core.maya.nodes.create.dg import dg_node
from smks_core.maya.nodes.create.dag import dag_node
from smks_core.maya.nodes.create.elements import RigElements
from smks_core.maya.nodes.xforms.constants import MAYA_IDENTITY


def create_rig_node(rig_node_type, core_name='new_rig_node#',
                    matrix=MAYA_IDENTITY,
                    naming_convention=DEFAULT_NAMING_CONVENTION, parent=None,
                    side=None, scale=DEFAULT_SCALE,
                    shape_direction=DEFAULT_AIM_AXIS,
                    shape_preset=DEFAULT_CONTROLLER,
                    transform_type=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new controller item
    """
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=rig_node_type, side=side)
    shape_type = RigElements.shape_type(rig_node_type)
    transform_type = transform_type if transform_type else (
        RigElements.transform_type(rig_node_type))
    new_controller = dag_node(name=name, parent=parent, shape_type=shape_type,
                              matrix=matrix, scale=scale,
                              shape_direction=shape_direction,
                              shape_preset=shape_preset,
                              transform_type=transform_type)
    return new_controller


def create_add_double_linear(core_name, side=None,
                             naming_convention=DEFAULT_NAMING_CONVENTION):
    """
    Create and return a new addDoubleLinear dg node
    :param core_name: core name used with the naming convention
    :type core_name: str
    :param side: side used with the naming convention
    :type side: str
    :param naming_convention: naming convention used to build the name
    :type naming_convention: NamingConvention
    :return: new addDoubleLinear node pymel instance
    :rtype: pm.AddDoubleLinear
    """
    item_type = MayaNodeType.ADD_DOUBLE_LINEAR
    name = naming_convention.get_name(core_name=core_name, item_type=item_type,
                                      side=side)
    new_node = dg_node(item_type, name=name)
    return new_node
