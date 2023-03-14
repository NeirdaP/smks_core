import pymel.core as pm
from smks_core.logging import LOGGER, Indent

from smks_core.utils.maya import IDENTITY
from smks_core.utils.maya.attributes import add_attr
from smks_core.utils.maya.attributes import AXES
from smks_core.utils.maya.xforms import MayaXforms

from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.rigging.elements import RigElements
from smks_core.rigging import DEFAULT_CONTROLLER
from smks_core.rigging import DEFAULT_FRAME
from smks_core.rigging import DEFAULT_TRANSFORM_TYPE
from smks_core.rigging import DEFAULT_AIM_AXIS
from smks_core.rigging import DEFAULT_SCALE
from smks_core.rigging import DEFAULT_GUIDE_RADIUS
from . import abstract
from . import shape


#  ____  _             _
# / ___|(_)_ __   __ _| | ___
# \___ \| | '_ \ / _` | |/ _ \
#  ___) | | | | | (_| | |  __/
# |____/|_|_| |_|\__, |_|\___|
#                |___/
class DefaultNames:
    TRANSFORM = 'new_null#'
    GROUP = 'new_group#'
    JOINT = 'new_joint#'
    BASE_JOINT = 'new_joint#'


MIN_RADIUS = 0.001


def transform(
        core_name=DefaultNames.TRANSFORM,
        matrix=IDENTITY,
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        side=None,
        scale=DEFAULT_SCALE):
    """
    Return a new joint item with a suffix _skin
    """
    _rig_element = RigElements.TRANSFORM
    return abstract.dag_node(
        name=naming_convention.get_name(
            core_name=core_name, item_type=_rig_element, side=side),
        matrix=matrix,
        parent=parent,
        scale=scale,
        transform_type=RigElements.transform_type(_rig_element)
    )


def group(
        core_name=DefaultNames.GROUP,
        matrix=IDENTITY,
        naming_convention=DEFAULT_NAMING_CONVENTION,
        extra_part='',
        parent=None,
        side=None,
        scale=DEFAULT_SCALE):
    """
    Return a new joint item with a suffix _skin
    """
    _rig_element = RigElements.GROUP
    return abstract.dag_node(
        name=naming_convention.get_name(
            core_name=core_name, item_type=_rig_element, side=side,
            extra_part=extra_part),
        matrix=matrix,
        parent=parent,
        scale=scale,
        transform_type=RigElements.transform_type(_rig_element)
    )


def joint(
        core_name=DefaultNames.JOINT,
        matrix=IDENTITY,
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        shape_type=None,
        side=None,
        extra_part='',
        scale=DEFAULT_SCALE,
        shape_direction=DEFAULT_AIM_AXIS,
        shape_preset=DEFAULT_CONTROLLER):
    """
    Return a new joint item with a suffix _skin
    """
    _rig_element = RigElements.JOINT
    return abstract.dag_node(
        name=naming_convention.get_name(
            core_name=core_name, item_type=_rig_element, extra_part=extra_part,
            side=side),
        parent=parent,
        shape_type=shape_type,
        matrix=matrix,
        scale=scale,
        shape_direction=shape_direction,
        shape_preset=shape_preset,
        transform_type=RigElements.transform_type(_rig_element)
    )


def base_joint(
        core_name=DefaultNames.BASE_JOINT,
        matrix=IDENTITY,
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        shape_type=None,
        side=None,
        extra_part='',
        scale=DEFAULT_SCALE,
        shape_direction=DEFAULT_AIM_AXIS,
        shape_preset=DEFAULT_CONTROLLER):
    """
    Return a new joint item with a suffix _jnt
    """
    _rig_element = RigElements.BASE_JOINT
    return abstract.dag_node(
        name=naming_convention.get_name(
            core_name=core_name, item_type=_rig_element, side=side,
            extra_part=extra_part),
        parent=parent,
        shape_type=shape_type if shape_type else RigElements.shape_type(_rig_element),
        matrix=matrix,
        scale=scale,
        shape_direction=shape_direction,
        shape_preset=shape_preset,
        transform_type=RigElements.transform_type(_rig_element)
    )


def preset_curve(
        core_name='new_preset_curve#',
        matrix=IDENTITY,
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        side=None,
        scale=DEFAULT_SCALE,
        shape_direction=DEFAULT_AIM_AXIS,
        shape_preset=DEFAULT_CONTROLLER,
        transform_type=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new nurbsCurve item
    """
    _rig_element = RigElements.NURBS_CURVE
    return abstract.dag_node(
        name=naming_convention.get_name(
            core_name=core_name, item_type=_rig_element, side=side),
        parent=parent,
        shape_type=_rig_element,
        matrix=matrix,
        scale=scale,
        shape_direction=shape_direction,
        shape_preset=shape_preset,
        transform_type=transform_type if transform_type else MayaXforms.TRANSFORM
    )


def controller(
        core_name='new_controller#',
        matrix=IDENTITY,
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        side=None,
        extra_part='',
        scale=DEFAULT_SCALE,
        shape_direction=DEFAULT_AIM_AXIS,
        shape_preset=DEFAULT_CONTROLLER,
        line_width=-1,
        transform_type=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new controller item
    """
    _rig_element = RigElements.CONTROLLER
    new_controller = abstract.dag_node(
        name=naming_convention.get_name(
            core_name=core_name, item_type=_rig_element, side=side,
            extra_part=extra_part),
        parent=parent,
        shape_type=RigElements.shape_type(_rig_element),
        matrix=matrix,
        scale=scale,
        shape_direction=shape_direction,
        shape_preset=shape_preset,
        transform_type=transform_type if transform_type else
        RigElements.transform_type(_rig_element),
        line_width=line_width
    )
    return new_controller


def frame(
        core_name='new_controller#',
        matrix=IDENTITY,
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        side=None,
        extra_part='',
        scale=DEFAULT_SCALE,
        shape_direction=DEFAULT_AIM_AXIS,
        shape_preset=DEFAULT_FRAME,
        transform_type=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new controller item
    """
    _rig_element = RigElements.FRAME
    new_controller = abstract.dag_node(
        name=naming_convention.get_name(
            core_name=core_name, item_type=_rig_element, side=side,
            extra_part=extra_part),
        parent=parent,
        shape_type=RigElements.shape_type(_rig_element),
        matrix=matrix,
        scale=scale,
        shape_direction=shape_direction,
        shape_preset=shape_preset,
        transform_type=transform_type if transform_type else RigElements.transform_type(
            _rig_element)
    )
    return new_controller


def locator(
        core_name='new_locator#',
        matrix=IDENTITY,
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        extra_part='',
        scale=DEFAULT_SCALE,
        side=None,
        transform_type=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new locator item
    """
    _rig_element = RigElements.LOCATOR
    return abstract.dag_node(
        name=naming_convention.get_name(
            core_name=core_name, item_type=_rig_element, side=side,
            extra_part=extra_part),
        parent=parent,
        shape_type=RigElements.shape_type(_rig_element),
        matrix=matrix,
        scale=scale,
        transform_type=transform_type if transform_type else RigElements.transform_type(
            _rig_element)
    )


def axes_locator(
        core_name='new_tri_locator#',
        matrix=IDENTITY,
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        scale=DEFAULT_SCALE,
        side=None,
        transform_type=DEFAULT_TRANSFORM_TYPE
):
    _rig_element = RigElements.LOCATOR
    _transform = abstract.dag_node(
        name=naming_convention.get_name(core_name=core_name,
                                        item_type=_rig_element,
                                        side=side),
        matrix=matrix,
        parent=parent,
        scale=scale,
        transform_type=transform_type if transform_type else RigElements.transform_type(
            _rig_element)
    )
    shape.create_axes_locator_shape(_transform)
    return _transform


def pole_vector(
        core_name='new_pole_vector#',
        matrix=IDENTITY,
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        extra_part='',
        scale=DEFAULT_SCALE,
        side=None,
        transform_type=DEFAULT_TRANSFORM_TYPE
):
    """
    Return a new locator item
    """
    _rig_element = RigElements.POLE_VECTOR
    return abstract.dag_node(
        name=naming_convention.get_name(core_name=core_name,
                                        item_type=_rig_element,
                                        side=side,
                                        extra_part=extra_part),
        parent=parent,
        # ref_transform=ref_transform,
        shape_type=RigElements.shape_type(_rig_element),
        matrix=matrix,
        scale=scale,
        transform_type=transform_type if transform_type else \
        RigElements.transform_type(_rig_element)
    )


def guide(
    core_name='new_guide_node#',
    matrix=IDENTITY,
    naming_convention=DEFAULT_NAMING_CONVENTION,
    parent=None,
    side=None,
    extra_part='',
    scale=DEFAULT_SCALE,
    # shape_type=None,
    shape_direction=DEFAULT_AIM_AXIS,
    # shape_preset=DEFAULT_CONTROLLER,
    transform_type=DEFAULT_TRANSFORM_TYPE
):
    ind = Indent(0)
    _rig_element = RigElements.GUIDE
    new_guide = abstract.dag_node(
        name=naming_convention.get_name(
            core_name=core_name, item_type=_rig_element, side=side,
            extra_part=extra_part),
        parent=parent,
        shape_type=RigElements.shape_type(_rig_element),
        matrix=matrix,
        scale=scale,
        shape_direction=shape_direction,
        shape_preset='sphere',
        transform_type=transform_type if transform_type else RigElements.transform_type(
            _rig_element)
    )
    shape.create_axes_locator_shape(new_guide)

    # Create leader radius attribute
    radius_attr = add_attr(
        new_guide, 'double', 'radius', min_value=MIN_RADIUS, dv=DEFAULT_GUIDE_RADIUS)
    # Connect new leader radius attribute in the shapes size attributes
    shapes = new_guide.getShapes()
    for _shape in shapes:
        connections = list(set(_shape.listConnections(_shape, type='makeNurbSphere')))
        if connections:
            for make_nurbs_sphere_node in connections:
                pm.connectAttr(radius_attr, make_nurbs_sphere_node.radius)
        else:
            for axis in [_.upper() for _ in AXES]:
                attribute_name = 'localScale{}'.format(axis)
                # check if shape has required attribute
                attr_full_name = '{}.{}'.format(_shape, attribute_name)
                attr_exists = pm.objExists(attr_full_name)
                if attr_exists:
                    shape_attr = pm.Attribute(attr_full_name)
                    # check if the attribute hase a non-negative value
                    if shape_attr.get() > 0:
                        # if so, connect it
                        pm.connectAttr(radius_attr, shape_attr)
    return new_guide


def eye_guide(
    core_name='new_guide_node#',
    matrix=IDENTITY,
    naming_convention=DEFAULT_NAMING_CONVENTION,
    parent=None,
    side=None,
    extra_part='',
    scale=DEFAULT_SCALE,
    # shape_type=None,
    shape_direction=DEFAULT_AIM_AXIS,
    # shape_preset=DEFAULT_CONTROLLER,
    transform_type=DEFAULT_TRANSFORM_TYPE
):
    ind = Indent(0)
    _rig_element = RigElements.GUIDE
    new_guide = abstract.dag_node(
        name=naming_convention.get_name(
            core_name=core_name, item_type=_rig_element, side=side,
            extra_part=extra_part),
        parent=parent,
        shape_type=RigElements.NURBS_CURVE,
        matrix=matrix,
        scale=scale,
        shape_direction=shape_direction,
        shape_preset='Cube',
        transform_type=transform_type if transform_type else RigElements.transform_type(
            _rig_element)
    )
    shape.create_axes_locator_shape(new_guide)

    # Create leader radius attribute
    radius_attr = add_attr(
        new_guide, 'double', 'radius', min_value=MIN_RADIUS, dv=DEFAULT_GUIDE_RADIUS)
    # Connect new leader radius attribute in the shapes size attributes
    shapes = new_guide.getShapes()
    for _shape in shapes:
        connections = list(set(_shape.listConnections(_shape, type='makeNurbSphere')))
        if connections:
            for make_nurbs_sphere_node in connections:
                pm.connectAttr(radius_attr, make_nurbs_sphere_node.radius)
        else:
            for axis in [_.upper() for _ in AXES]:
                attribute_name = 'localScale{}'.format(axis)
                # check if shape has required attribute
                attr_full_name = '{}.{}'.format(_shape, attribute_name)
                attr_exists = pm.objExists(attr_full_name)
                if attr_exists:
                    shape_attr = pm.Attribute(attr_full_name)
                    # check if the attribute hase a non-negative value
                    if shape_attr.get() > 0:
                        # if so, connect it
                        pm.connectAttr(radius_attr, shape_attr)
    return new_guide


def rig_node(
        rig_node_type,
        core_name='new_rig_node#',
        matrix=IDENTITY,
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        side=None,
        scale=DEFAULT_SCALE,
        # shape_type=None,
        shape_direction=DEFAULT_AIM_AXIS,
        shape_preset=DEFAULT_CONTROLLER,
        transform_type=DEFAULT_TRANSFORM_TYPE
):
    """
    Return a new controller item
    """
    # rig_node_shape_type = FUNCTIONAL_SHAPES.get(rig_node_type, None)
    # rig_node_transform_type = FUNCTIONAL_TRANSFORMS.get(
    #     rig_node_type, transform_type)
    new_controller = abstract.dag_node(
        name=naming_convention.get_name(
            core_name=core_name, item_type=rig_node_type, side=side),
        parent=parent,
        # ref_transform=ref_transform,
        shape_type=RigElements.shape_type(rig_node_type),
        matrix=matrix,
        scale=scale,
        shape_direction=shape_direction,
        shape_preset=shape_preset,
        transform_type=transform_type if transform_type else RigElements.transform_type(
            rig_node_type)
    )
    return new_controller


def add_double_linear(
        core_name, side=None, naming_convention=DEFAULT_NAMING_CONVENTION):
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
    item_type = 'addDoubleLinear'
    name = naming_convention.get_name(
        core_name=core_name, item_type=item_type, side=side)
    new_node = abstract.dg_node(item_type, name=name)
    return new_node
