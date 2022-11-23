import pymel.core as pm
from smks_core.logging import LOGGER, Indent

from smks_core.utils.maya import IDENTITY
from smks_core.utils.maya.attributes import add_attr
from smks_core.utils.maya.attributes import AXES

from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.rigging import DEFAULT_CONTROLLER
from smks_core.rigging import DEFAULT_FRAME
from smks_core.rigging import DEFAULT_TRANSFORM_TYPE
# from smks_core.rigging import DEFAULT_DIRECTION
from smks_core.rigging import DEFAULT_AIM_AXIS
from smks_core.rigging import DEFAULT_SCALE
from . import abstract
from . import shape

#  ____  _             _
# / ___|(_)_ __   __ _| | ___
# \___ \| | '_ \ / _` | |/ _ \
#  ___) | | | | | (_| | |  __/
# |____/|_|_| |_|\__, |_|\___|
#                |___/
DEFAULT_TRANSFORM_NAME = 'new_null#'
DEFAULT_GROUP_NAME = 'new_group#'
DEFAULT_JOINT_NAME = 'new_joint#'
DEFAULT_BASE_JOINT_NAME = 'new_joint#'

MIN_RADIUS = 0.001

# Return valid maya transform type for each specific functional type used in
# rigging
FUNCTIONAL_TRANSFORMS = {
    'transform': 'transform',
    'group': 'transform',
    'null': 'transform',
    'joint': 'joint',
    'base_joint': 'joint',
    'skin_joint': 'joint',
}
# Return valid maya shape type for each specific functional type used in
# rigging
FUNCTIONAL_SHAPES = {
    'nurbsCurve': 'nurbsCurve',
    'controller': 'nurbsCurve',
    'preset_curve': 'nurbsCurve',
    'frame': 'nurbsCurve',
    'locator': 'locator',
    'pole_vector': 'locator',
    'guide': 'nurbsSurface',
}


def transform(
        core_name=DEFAULT_TRANSFORM_NAME,
        matrix=IDENTITY,
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        side=None,
        scale=DEFAULT_SCALE):
    """
    Return a new joint item with a suffix _skin
    """
    item_function = 'transform'
    name = naming_convention.get_name(
        core_name=core_name, item_type=item_function, side=side)
    return abstract.dag_node(
        name=name,
        matrix=matrix,
        parent=parent,
        scale=scale,
        transform_type=FUNCTIONAL_TRANSFORMS.get(item_function))


def group(
        core_name=DEFAULT_GROUP_NAME,
        matrix=IDENTITY,
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        side=None,
        scale=DEFAULT_SCALE):
    """
    Return a new joint item with a suffix _skin
    """
    item_function = 'group'
    name = naming_convention.get_name(
        core_name=core_name, item_type=item_function, side=side)
    return abstract.dag_node(
        name=name,
        matrix=matrix,
        parent=parent,
        scale=scale,
        transform_type=FUNCTIONAL_TRANSFORMS.get(item_function))


def joint(
        core_name=DEFAULT_JOINT_NAME,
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
    item_function = 'joint'
    name = naming_convention.get_name(
        core_name=core_name, item_type=item_function, extra_part=extra_part, side=side)
    return abstract.dag_node(
        name=name,
        parent=parent,
        shape_type=shape_type,
        matrix=matrix,
        scale=scale,
        shape_direction=shape_direction,
        shape_preset=shape_preset,
        transform_type=FUNCTIONAL_TRANSFORMS.get(item_function))


def base_joint(
        core_name=DEFAULT_BASE_JOINT_NAME,
        matrix=IDENTITY,
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        shape_type=None,
        side=None,
        scale=DEFAULT_SCALE,
        shape_direction=DEFAULT_AIM_AXIS,
        shape_preset=DEFAULT_CONTROLLER):
    """
    Return a new joint item with a suffix _jnt
    """
    item_function = 'base_joint'
    name = naming_convention.get_name(
        core_name=core_name, item_type=item_function, side=side)
    return abstract.dag_node(
        name=name,
        parent=parent,
        shape_type=shape_type,
        matrix=matrix,
        scale=scale,
        shape_direction=shape_direction,
        shape_preset=shape_preset,
        transform_type=FUNCTIONAL_TRANSFORMS.get(item_function))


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
    item_function = 'nurbsCurve'
    name = naming_convention.get_name(
        core_name=core_name, item_type=item_function, side=side)
    return abstract.dag_node(
        name=name,
        parent=parent,
        shape_type=FUNCTIONAL_SHAPES.get(item_function),
        matrix=matrix,
        scale=scale,
        shape_direction=shape_direction,
        shape_preset=shape_preset,
        transform_type=transform_type)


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
        transform_type=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new controller item
    """
    item_function = 'controller'
    name = naming_convention.get_name(
        core_name=core_name, item_type=item_function, side=side, extra_part= extra_part)
    new_controller = abstract.dag_node(
        name=name,
        parent=parent,
        shape_type=FUNCTIONAL_SHAPES.get(item_function),
        matrix=matrix,
        scale=scale,
        shape_direction=shape_direction,
        shape_preset=shape_preset)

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
    item_function = 'frame'
    name = naming_convention.get_name(
        core_name=core_name, item_type=item_function, side=side,
        extra_part=extra_part
    )
    new_controller = abstract.dag_node(
        name=name,
        parent=parent,
        shape_type=FUNCTIONAL_SHAPES.get(item_function),
        matrix=matrix,
        scale=scale,
        shape_direction=shape_direction,
        shape_preset=shape_preset)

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
    item_function = 'locator'
    name = naming_convention.get_name(
        core_name=core_name, item_type=item_function, side=side,
        extra_part=extra_part)
    return abstract.dag_node(
        name=name,
        parent=parent,
        shape_type=FUNCTIONAL_SHAPES.get(item_function),
        matrix=matrix,
        scale=scale,
        transform_type=transform_type)


def axes_locator(
        core_name='new_tri_locator#',
        matrix=IDENTITY,
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        scale=DEFAULT_SCALE,
        side=None,
        transform_type=DEFAULT_TRANSFORM_TYPE):
    name = naming_convention.get_name(
        core_name=core_name, item_type='locator', side=side)
    _transform = abstract.dag_node(
        name=name,
        matrix=matrix,
        parent=parent,
        scale=scale,
        transform_type=transform_type)
    shape.create_axes_locator_shape(_transform)
    return _transform


def pole_vector(
        core_name='new_pole_vector#',
        matrix=IDENTITY,
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        scale=DEFAULT_SCALE,
        side=None,
        transform_type=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new locator item
    """
    item_function = 'pole_vector'
    name = naming_convention.get_name(
        core_name=core_name, item_type=item_function, side=side)
    return abstract.dag_node(
        name=name,
        parent=parent,
        # ref_transform=ref_transform,
        shape_type=FUNCTIONAL_SHAPES.get(item_function),
        matrix=matrix,
        scale=scale,
        transform_type=DEFAULT_TRANSFORM_TYPE)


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
    item_function = 'guide'
    name = naming_convention.get_name(
        core_name=core_name, item_type=item_function, side=side,
        extra_part=extra_part)
    new_guide = abstract.dag_node(
        name=name,
        parent=parent,
        shape_type=FUNCTIONAL_SHAPES.get(item_function),
        matrix=matrix,
        scale=scale,
        shape_direction=shape_direction,
        shape_preset='sphere',
        transform_type=transform_type
    )
    shape.create_axes_locator_shape(new_guide)

    # Create leader radius attribute
    radius_attr = add_attr(new_guide, 'double', 'radius', min_value=MIN_RADIUS)

    # Connect new leader radius attribute in the shapes size attributes
    shapes = new_guide.getShapes()
    LOGGER.info('{}shapes: {}'.format(ind.nt(), shapes))
    for _shape in shapes:
        LOGGER.info('{}_shape: {}'.format(ind.nt(1), _shape))
        connections = list(set(_shape.listConnections(_shape,
                                                  type='makeNurbSphere')))
        if connections:
            for make_nurbs_sphere_node in connections:
                LOGGER.info('{}connectAttr: {} > {}'.format(
                    ind.nt(4), radius_attr, make_nurbs_sphere_node.radius))
                pm.connectAttr(radius_attr, make_nurbs_sphere_node.radius)
        else:
            for axis in [_.upper() for _ in AXES]:
                attribute_name = 'localScale{}'.format(axis)
                # check if shape has required attribute
                attr_full_name = '{}.{}'.format(_shape, attribute_name)
                LOGGER.info(
                    '{}attr_full_name: {}'.format(ind.nt(2), attr_full_name))
                attr_exists = pm.objExists(attr_full_name)
                LOGGER.info('{}attr_exists: {}'.format(ind.nt(2), attr_exists))
                if attr_exists:
                    shape_attr = pm.Attribute(attr_full_name)
                    LOGGER.info(
                        '{}shape_attr: {}'.format(ind.nt(3), shape_attr))
                    # check if the attribute hase a non negative value
                    if shape_attr.get() > 0:
                        # if so, connect it
                        LOGGER.info('{}connectAttr: {} > {}'.format(
                            ind.nt(4), radius_attr, shape_attr))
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

    rig_node_shape_type = FUNCTIONAL_SHAPES.get(rig_node_type, None)
    rig_node_transform_type = FUNCTIONAL_TRANSFORMS.get(
        rig_node_type, transform_type)

    name = naming_convention.get_name(
        core_name=core_name, item_type=rig_node_type, side=side)
    new_controller = abstract.dag_node(
        name=name,
        parent=parent,
        # ref_transform=ref_transform,
        shape_type=rig_node_shape_type,
        matrix=matrix,
        scale=scale,
        shape_direction=shape_direction,
        shape_preset=shape_preset,
        transform_type=rig_node_transform_type)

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
