from smks_core.utils.maya.lib import IDENTITY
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
    name = naming_convention.get_name(
        core_name=core_name, item_type='transform', side=side)
    return abstract.dag_node(
        name=name,
        matrix=matrix,
        parent=parent,
        scale=scale,
        transform_type='transform')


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
    name = naming_convention.get_name(
        core_name=core_name, item_type='group', side=side)
    return abstract.dag_node(
        name=name,
        matrix=matrix,
        parent=parent,
        scale=scale,
        transform_type='transform')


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
    name = naming_convention.get_name(
        core_name=core_name, item_type='joint', extra_part=extra_part, side=side)
    return abstract.dag_node(
        name=name,
        parent=parent,
        shape_type=shape_type,
        matrix=matrix,
        scale=scale,
        shape_direction=shape_direction,
        shape_preset=shape_preset,
        transform_type='joint')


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
    name = naming_convention.get_name(
        core_name=core_name, item_type='base_joint', side=side)
    return abstract.dag_node(
        name=name,
        parent=parent,
        shape_type=shape_type,
        matrix=matrix,
        scale=scale,
        shape_direction=shape_direction,
        shape_preset=shape_preset,
        transform_type='joint')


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
    name = naming_convention.get_name(
        core_name=core_name, item_type='nurbsCurve', side=side)
    return abstract.dag_node(
        name=name,
        parent=parent,
        shape_type='nurbsCurve',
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
    name = naming_convention.get_name(
        core_name=core_name, item_type='controller', side=side, extra_part= extra_part)
    new_controller = abstract.dag_node(
        name=name,
        parent=parent,
        shape_type='nurbsCurve',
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
        scale=DEFAULT_SCALE,
        shape_direction=DEFAULT_AIM_AXIS,
        shape_preset=DEFAULT_FRAME,
        transform_type=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new controller item
    """
    name = naming_convention.get_name(
        core_name=core_name, item_type='frame', side=side)
    new_controller = abstract.dag_node(
        name=name,
        parent=parent,
        shape_type='nurbsCurve',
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
    name = naming_convention.get_name(
        core_name=core_name, item_type='locator', side=side,
        extra_part=extra_part)
    return abstract.dag_node(
        name=name,
        parent=parent,
        shape_type='locator',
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
    transform = abstract.dag_node(
        name=name,
        matrix=matrix,
        parent=parent,
        scale=scale,
        transform_type=transform_type)
    shape.create_axes_locator_shape(transform)
    return transform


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

# def guide():
#     cmds.sphere(n=new_item_name, radius=radius)
