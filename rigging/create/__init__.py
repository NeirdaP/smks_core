from smks_core.rigging import DEFAULT_CONTROLLER
from smks_core.utils.maya.lib import IDENTITY
from smks_core.rigging import DEFAULT_TRANSFORM_TYPE
from smks_core.rigging import DEFAULT_DIRECTION, DEFAULT_SCALE
from smks_core.rigging.create import abstract
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION


def create_preset_curve(
        core_name='new_preset_curve#',
        matrix=list(IDENTITY),
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        ref_transform=None,
        side=None,
        scale=DEFAULT_SCALE,
        shape_direction=DEFAULT_DIRECTION,
        shape_preset=DEFAULT_CONTROLLER,
        transform_type=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new nurbsCurve item
    """
    name = naming_convention.get_name(
        core_name=core_name, item_type='controller', side=side)
    return abstract.create_dag_node(
        name=name,
        parent=parent,
        ref_transform=ref_transform,
        shape_type='nurbsCurve',
        matrix=matrix,
        scale=scale,
        shape_direction=shape_direction,
        shape_preset=shape_preset,
        transform_type=transform_type)


def create_controller(
        core_name='new_controller#',
        matrix=list(IDENTITY),
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        ref_transform=None,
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
    return abstract.create_dag_node(
        name=name,
        parent=parent,
        ref_transform=ref_transform,
        shape_type='nurbsCurve',
        matrix=matrix,
        scale=scale,
        shape_direction=shape_direction,
        shape_preset=shape_preset)


def create_locator(
        core_name='new_locator#',
        matrix=list(IDENTITY),
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        ref_transform=None,
        scale=DEFAULT_SCALE,
        side=None,
        transform_type=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new locator item
    """
    name = naming_convention.get_name(
        core_name=core_name, item_type='locator', side=side)
    return abstract.create_dag_node(
        name=name,
        parent=parent,
        ref_transform=ref_transform,
        shape_type='locator',
        matrix=matrix,
        scale=scale,
        transform_type=DEFAULT_TRANSFORM_TYPE)
