from __future__ import annotations

"""Rig Tools Module."""

import pymel.core as pm
from pymel.core import PyNode
from pymel.core.nodetypes import Transform, Joint

# Core - Utils
from smks_core.src.smks_utils.maths import Vector3
from smks_core.src.smks_utils.linguistics.naming_conventions import (
    get_side_from_position)
from smks_core.src.smks_utils.linguistics import SideName
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya

from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.naming_conventions.maya_naming_convention import (
    MayaNamingConvention)

# Core - Maya - Nodes

from smks_core.src.maya.core.nodes.dg import MayaDgType

from smks_core.src.maya.core.nodes.xforms.utils import get_world_position

from smks_core.src.maya.core.nodes.dag.transforms.enums import (MayaXform)

# Projects
from smks_core.src.projects.RRDC.patches import _set_rotate_orders


# def create_controller(shape_preset: ShapePreset,
#                       name='new_controller',
#                       suffix='anim',
#                       direction=(0, 1, 0),
#                       scale=(1, 1, 1),
#                       naming_convention=DEFAULT_NAMING_CONVENTION):
#     """DEPRECATED
#     Create Controller."""
#     shapes_dicts = get_shape_dicts(shape_preset)
#
#     side = naming_convention.get_side_from_name(name)
#     name = naming_convention.get_name(name, RigDagType.CONTROLLER, side=side)
#     curve_item = build_curve({shape_preset.value: shapes_dicts},
#                              direction=direction,
#                              scale=scale,
#                              name=name,
#                              suffix=suffix)
#     return curve_item


# def get_parent(item, force_parent=None):
#     # item_relatives = pm.listRelatives(item, p=True)
#     LOGGER.debug('Detecting item_parent...')
#     if force_parent:
#         if not pm.objExists(force_parent):
#             raise NameError("Given force_parent '{}' does not exist.".format(
#                 force_parent))
#         return force_parent
#     return item.getParent()


def get_item_scale_vector_from_scalar(item: Transform | Joint,
                                      scale: float=None,
                                      min_scale_value: float=0.1) -> Vector3:
    """

    Args:
        item: item to get scale from
        scale: optional scale value returned if item has no radius attribute.
        If None, then the DEFAULT_SCALE constant value will be returned.
        min_scale_value: minimum scale value, returned if scale is inferior

    Returns:
        A strictly positive and uniform three axes scale value, based on
        given item's radius attribute. If item has no such attribute,
        then returns any given optional scale value, and if None, then returns
        the DEFAULT_SCALE constant value.
    """
    try:
        scale = item.radius.get() * pm.jointDisplayScale(q=True)
    except AttributeError as e:
        LOGGER.warning(str(e))
        if scale is None:
            scale = 1.0
        else:
            LOGGER.warning(f'Using given optional scale value: {scale}')

    if scale <= min_scale_value:
        LOGGER.warning(f'Expected a scale value superior to {min_scale_value}'
                       f', got {scale}.')
        scale = min_scale_value
    return Vector3(*(scale,) * 3)


def joints_from_cvs(
        long_name_curve: str, base_name: str=None, parent=False,
        auto_side: bool=False,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION) \
        -> list[Joint]:
    """
    Create a join chain with one joint per control vertex on the input crv.
    Args:
        long_name_curve: long name of the curve
        base_name: optional name override
        parent: Set to True to parent the joints together during creation.
        auto_side: set to True to automatically detect sides. Defaults to False
        naming_convention: naming convention instance

    Returns:
        List of joints
    """
    if not pm.objExists(long_name_curve):
        raise RuntimeError('Given curve does not exist.')

    curve = long_name_curve.split('|')[-1]

    if base_name is None:
        base_name = str(curve)

    joints = []
    cvs = pm.ls(f'{curve}.cv[*]', flatten=True)
    pm.select(clear=True)
    for i, cv in enumerate(cvs):
        position = get_world_position(str(cv))
        if not parent:
            pm.select(clear=True)

        if auto_side:
            side = get_side_from_position(Vector3(*position))
        else:
            side = None

        name = naming_convention.compute_name(base_name, MayaXform.JOINT,
                                              side=side, extra_part=str(i))
        joints.append(pm.joint(p=position, name=name))
    return joints


def clean_rig():
    """Clean Auto Rig from useless items."""
    # Remove skin1
    for part in ('arm', 'hand'):
        items_to_remove = pm.ls('?_{}_skin1'.format(part))
        try:
            pm.delete(items_to_remove)
        except Exception as e:
            print(e)


def get_controllers():
    return pm.ls('*anim', '*:*anim', type='transform')


def set_rotate_orders(items=None):
    """
    Set items rotate order settable and visible in the channel box but
    non-keyable.
    """
    if items is None:
        items = get_controllers()
    try:
        _set_rotate_orders(items)
    except Exception as e:
        LOGGER.warning(f'The following exception occurred: {str(e)}')
        pass


def create_named_node(
        core_name: str, node_type: MayaDgType, side: SideName=None,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION) \
        -> PyNode:
    """
    Create a node named according to its type, side and naming_convention.
    Args:
        core_name: shortest identifying name part
        node_type:
        side:
        naming_convention:

    Returns:
        A pymel node instance.

    """
    name = naming_convention.compute_name(core_name, node_type, side=side)
    return pm.createNode(node_type, name)


