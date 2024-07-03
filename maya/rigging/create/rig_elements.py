from pymel import core as pm

from smks_core.maya.attributes.add import add_attr
from smks_core.maya.axes import AXES

from smks_core.maya.naming_conventions import DEFAULT_NAMING_CONVENTION

from smks_core.maya.nodes import NodeType

from smks_core.maya.rigging.constants import (DEFAULT_SCALE,
                                              DEFAULT_GUIDE_RADIUS,
                                              DEFAULT_AIM_AXIS,
                                              DEFAULT_TRANSFORM_TYPE,
                                              DEFAULT_CONTROLLER,
                                              DEFAULT_FRAME)
from smks_core.maya.rigging.create.abstract import dag_node, dg_node
from smks_core.maya.rigging.create.config import MIN_RADIUS
from smks_core.maya.rigging.create.shape import create_axes_locator_shape
from smks_core.maya.rigging.elements import RigElements
from smks_core.maya.rigging.shapes.presets.config import ShapePreset
from smks_core.maya.xforms.constants import IDENTITY


def create_guide_lock(core_name='new_guide_lock#', matrix=IDENTITY,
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


def create_frame(
        core_name='new_controller#', matrix=IDENTITY,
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


def create_locator(core_name='new_locator#', matrix=IDENTITY,
                   naming_convention=DEFAULT_NAMING_CONVENTION, parent=None,
                   extra_part='', scale=DEFAULT_SCALE, side=None,
                   transform_type=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new locator item
    """
    _rig_element = RigElements.LOCATOR
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=_rig_element, side=side,
                                      extra_part=extra_part)
    transform_type = transform_type if transform_type else (
        RigElements.transform_type(
            _rig_element))
    shape_type = RigElements.shape_type(_rig_element)
    return dag_node(name=name, parent=parent, shape_type=shape_type,
                             matrix=matrix, scale=scale,
                             transform_type=transform_type)


def create_axes_locator(core_name='new_tri_locator#', matrix=IDENTITY,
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


def create_pole_vector(core_name='new_pole_vector#', matrix=IDENTITY,
                naming_convention=DEFAULT_NAMING_CONVENTION, parent=None,
                extra_part='', scale=DEFAULT_SCALE, side=None,
                transform_type=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new locator item
    """
    _rig_element = RigElements.POLE_VECTOR
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=_rig_element, side=side,
                                      extra_part=extra_part)
    shape_type = RigElements.shape_type(_rig_element)
    transform_type = transform_type if transform_type else (
        RigElements.transform_type(_rig_element))
    return dag_node(name=name, parent=parent, shape_type=shape_type,
                    matrix=matrix, scale=scale, transform_type=transform_type)


def create_guide(core_name='new_guide_node#', matrix=IDENTITY,
                 naming_convention=DEFAULT_NAMING_CONVENTION, parent=None,
                 side=None,
                 extra_part='', scale=DEFAULT_SCALE,
                 shape_direction=DEFAULT_AIM_AXIS,
                 transform_type=DEFAULT_TRANSFORM_TYPE):
    _rig_element = RigElements.GUIDE
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=_rig_element, side=side,
                                      extra_part=extra_part)
    shape_type = RigElements.shape_type(_rig_element)
    transform_type = transform_type if transform_type else (
        RigElements.transform_type(_rig_element))
    new_guide = dag_node(name=name, parent=parent, shape_type=shape_type,
                         matrix=matrix, scale=scale,
                         shape_direction=shape_direction,
                         shape_preset=ShapePreset.SPHERE,
                         transform_type=transform_type)

    create_axes_locator_shape(new_guide)

    # Create leader radius attribute
    radius_attr = add_attr(new_guide, 'double', 'radius',
                           min_value=MIN_RADIUS,
                           dv=DEFAULT_GUIDE_RADIUS)
    # Connect new leader radius attribute in the shapes size attributes
    shapes = new_guide.getShapes()
    for _shape in shapes:
        connections = list(set(_shape.listConnections(_shape,
                                                      type='makeNurbSphere')))
        if connections:
            for make_nurbs_sphere_node in connections:
                pm.connectAttr(radius_attr, make_nurbs_sphere_node.radius)
        else:
            for axis in [_.upper() for _ in AXES]:
                attribute_name = f'localScale{axis}'
                # check if shape has required attribute
                attr_full_name = f'{_shape}.{attribute_name}'
                attr_exists = pm.objExists(attr_full_name)
                if attr_exists:
                    shape_attr = pm.PyNode(attr_full_name)
                    # check if the attribute hase a non-negative value
                    if shape_attr.get() > 0:
                        # if so, connect it
                        pm.connectAttr(radius_attr, shape_attr)
    return new_guide


def create_eye_guide(core_name='new_guide_node#', matrix=IDENTITY,
                     naming_convention=DEFAULT_NAMING_CONVENTION, parent=None,
                     side=None, extra_part='', scale=DEFAULT_SCALE,
                     # shape_type=None,
                     shape_direction=DEFAULT_AIM_AXIS,
                     # shape_preset=DEFAULT_CONTROLLER,
                     transform_type=DEFAULT_TRANSFORM_TYPE):
    _rig_element = RigElements.GUIDE
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=_rig_element, side=side,
                                      extra_part=extra_part)
    transform_type = transform_type if transform_type else (
        RigElements.transform_type(_rig_element))
    new_guide = dag_node(name=name, parent=parent,
                         shape_type=RigElements.NURBS_CURVE, matrix=matrix,
                         scale=scale, shape_direction=shape_direction,
                         shape_preset='Cube', transform_type=transform_type)
    create_axes_locator_shape(new_guide)

    # Create leader radius attribute
    radius_attr = add_attr(new_guide, 'double', 'radius',
                           min_value=MIN_RADIUS, dv=DEFAULT_GUIDE_RADIUS)
    # Connect new leader radius attribute in the shapes size attributes
    shapes = new_guide.getShapes()
    for _shape in shapes:
        connections = list(set(_shape.listConnections(_shape,
                                                      type='makeNurbSphere')))
        if connections:
            for make_nurbs_sphere_node in connections:
                pm.connectAttr(radius_attr, make_nurbs_sphere_node.radius)
        else:
            for axis in [_.upper() for _ in AXES]:
                attribute_name = f'localScale{axis}'
                # check if shape has required attribute
                attr_full_name = f'{_shape}.{attribute_name}'
                attr_exists = pm.objExists(attr_full_name)
                if attr_exists:
                    shape_attr = pm.PyNode(attr_full_name)
                    # check if the attribute hase a non-negative value
                    if shape_attr.get() > 0:
                        # if so, connect it
                        pm.connectAttr(radius_attr, shape_attr)
    return new_guide


def create_rig_node(rig_node_type, core_name='new_rig_node#', matrix=IDENTITY,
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
    item_type = NodeType.ADD_DOUBLE_LINEAR
    name = naming_convention.get_name(core_name=core_name, item_type=item_type,
                                      side=side)
    new_node = dg_node(item_type, name=name)
    return new_node
