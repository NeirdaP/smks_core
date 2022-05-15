from smks_core.rigging import DEFAULT_CONTROLLER
from smks_core.utils.maya.lib import IDENTITY
from smks_core.rigging import DEFAULT_TRANSFORM_TYPE
from smks_core.rigging import DEFAULT_DIRECTION, DEFAULT_SCALE
from smks_core.rigging.create import abstract
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION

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

DEFAULT_GROUP_NAME = 'new_group#'
DEFAULT_GROUP_NAME = 'new_group#'
DEFAULT_GROUP_NAME = 'new_group#'


def transform(
        core_name=DEFAULT_TRANSFORM_NAME,
        matrix=list(IDENTITY),
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        side=None,
        scale=DEFAULT_SCALE):
    """
    Return a new joint item with a suffix _skin
    """
    name = naming_convention.get_name(
        core_name=core_name, item_type='transform', side=side)
    return abstract.dag_node(
        name=name,
        matrix=matrix,
        parent=parent,
        # ref_transform=ref_transform,
        scale=scale,
        transform_type='transform')


def group(
        core_name=DEFAULT_GROUP_NAME,
        matrix=list(IDENTITY),
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        side=None,
        scale=DEFAULT_SCALE):
    """
    Return a new joint item with a suffix _skin
    """
    name = naming_convention.get_name(
        core_name=core_name, item_type='group', side=side)
    return abstract.dag_node(
        name=name,
        matrix=matrix,
        parent=parent,
        # ref_transform=ref_transform,
        scale=scale,
        transform_type='transform')


def joint(
        core_name=DEFAULT_JOINT_NAME,
        matrix=list(IDENTITY),
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        shape_type=None,
        side=None,
        scale=DEFAULT_SCALE,
        shape_direction=DEFAULT_DIRECTION,
        shape_preset=DEFAULT_CONTROLLER):
    """
    Return a new joint item with a suffix _skin
    """
    name = naming_convention.get_name(
        core_name=core_name, item_type='joint', side=side)
    return abstract.dag_node(
        name=name,
        parent=parent,
        # ref_transform=ref_transform,
        shape_type=shape_type,
        matrix=matrix,
        scale=scale,
        shape_direction=shape_direction,
        shape_preset=shape_preset,
        transform_type='joint')


def base_joint(
        core_name=DEFAULT_BASE_JOINT_NAME,
        matrix=list(IDENTITY),
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        shape_type=None,
        side=None,
        scale=DEFAULT_SCALE,
        shape_direction=DEFAULT_DIRECTION,
        shape_preset=DEFAULT_CONTROLLER):
    """
    Return a new joint item with a suffix _jnt
    """
    name = naming_convention.get_name(
        core_name=core_name, item_type='base_joint', side=side)
    return abstract.dag_node(
        name=name,
        parent=parent,
        # ref_transform=ref_transform,
        shape_type=shape_type,
        matrix=matrix,
        scale=scale,
        shape_direction=shape_direction,
        shape_preset=shape_preset,
        transform_type='joint')


def preset_curve(
        core_name='new_preset_curve#',
        matrix=list(IDENTITY),
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        side=None,
        scale=DEFAULT_SCALE,
        shape_direction=DEFAULT_DIRECTION,
        shape_preset=DEFAULT_CONTROLLER,
        transform_type=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new nurbsCurve item
    """
    name = naming_convention.get_name(
        core_name=core_name, item_type='nurbsCurve', side=side)
    return abstract.dag_node(
        name=name,
        parent=parent,
        # ref_transform=ref_transform,
        shape_type='nurbsCurve',
        matrix=matrix,
        scale=scale,
        shape_direction=shape_direction,
        shape_preset=shape_preset,
        transform_type=transform_type)


def controller(
        core_name='new_controller#',
        matrix=list(IDENTITY),
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        side=None,
        scale=DEFAULT_SCALE,
        shape_direction=DEFAULT_DIRECTION,
        shape_preset=DEFAULT_CONTROLLER,
        transform_type=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new controller item
    """
    name = naming_convention.get_name(
        core_name=core_name, item_type='controller', side=side)
    new_controller = abstract.dag_node(
        name=name,
        parent=parent,
        # ref_transform=ref_transform,
        shape_type='nurbsCurve',
        matrix=matrix,
        scale=scale,
        shape_direction=shape_direction,
        shape_preset=shape_preset)

    return new_controller


def locator(
        core_name='new_locator#',
        matrix=list(IDENTITY),
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        scale=DEFAULT_SCALE,
        side=None,
        transform_type=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new locator item
    """
    name = naming_convention.get_name(
        core_name=core_name, item_type='locator', side=side)
    return abstract.dag_node(
        name=name,
        parent=parent,
        shape_type='locator',
        matrix=matrix,
        scale=scale,
        transform_type=transform_type)


def tri_locator(
        core_name='new_tri_locator#',
        matrix=list(IDENTITY),
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        scale=DEFAULT_SCALE,
        side=None,
        transform_type=DEFAULT_TRANSFORM_TYPE):
    from smks_core.rigging.create import shape
    from smks_core.utils.maya import display
    import pymel.core as pm

    new_tri_loc = locator(
        core_name=core_name,
        matrix=matrix,
        naming_convention=naming_convention,
        parent=parent,
        scale=scale,
        side=side,
        transform_type=transform_type)
    pm.delete(new_tri_loc.getShapes())

    settings = {
        'x': 'red',
        'y': 'green',
        'z': 'blue',
    }

    for axis in 'xyz':
        new_shapes = shape.create_shape(
            shape_type='locator',
            transform=new_tri_loc,
            name='{}_{}'.format(new_tri_loc.shortName(), axis))
        new_shape = new_shapes[0]
        new_shape.localScale.set(0, 0, 0)
        pm.setAttr('{}.localScale{}'.format(new_shape, axis.upper()), 1)
        color_name = settings.get(axis)
        display.set_color(new_shape, color_name)
    return new_tri_loc


def pole_vector(
        core_name='new_pole_vector#',
        matrix=list(IDENTITY),
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        scale=DEFAULT_SCALE,
        side=None,
        transform_type=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new locator item
    """
    name = naming_convention.get_name(
        core_name=core_name, item_type='pole_vector', side=side)
    return abstract.dag_node(
        name=name,
        parent=parent,
        # ref_transform=ref_transform,
        shape_type='locator',
        matrix=matrix,
        scale=scale,
        transform_type=DEFAULT_TRANSFORM_TYPE)


def rig_node(
        rig_node_type,
        core_name='new_rig_node#',
        matrix=list(IDENTITY),
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        side=None,
        scale=DEFAULT_SCALE,
        # shape_type=None,
        shape_direction=DEFAULT_DIRECTION,
        shape_preset=DEFAULT_CONTROLLER,
        transform_type=DEFAULT_TRANSFORM_TYPE
):
    """
    Return a new controller item
    """
    shape_types = {
        'locator': 'locator',
        'pole_vector': 'locator',
        'controller': 'nurbsCurve',
        'preset_curve': 'nurbsCurve',
    }

    transform_types = {
        'joint': 'joint',
        'base_joint': 'joint',
        'skin_joint': 'joint',
        'group': 'transform',
        'transform': 'transform',
    }

    rig_node_shape_type = shape_types.get(rig_node_type, None)
    rig_node_transform_type = transform_types.get(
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
