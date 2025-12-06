"""Rig Tools Module."""

import pymel.core as pm
from pymel.core import PyNode
from pymel.core.nodetypes import Transform, Joint

# Core - Utils
from smks_core.src.smks_utils.maths import Vector3
from smks_core.src.smks_utils.python import check_type
from smks_core.src.smks_utils.linguistics.naming_conventions import (
    get_side_from_position)
from smks_core.src.smks_utils.linguistics import SideName
from smks_core.src.smks_utils.logging import LOGGER, SPACE

# Core - Maya
from smks_core.src.maya.decorators import undoable

from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.naming_conventions.maya_naming_convention import (
    MayaNamingConvention)

# Core - Maya - Nodes
from smks_core.src.maya.core.nodes.attributes.connections import (
    connect_attribute_lists)
from smks_core.src.maya.core.nodes.dag.hierarchy import add_null

from smks_core.src.maya.core.nodes.dg import MayaDgType

from smks_core.src.maya.core.nodes.xforms.cmds import (get_world_position,
                                                       TRANSFORM_TYPES)
from smks_core.src.maya.core.nodes.xforms.enums import MayaXform

from smks_core.src.maya.core.nodes.xforms.joints.constants import (
    JointDisplayModes)
from smks_core.src.maya.core.nodes.xforms.joints.joints import set_draw_style

from smks_core.src.maya.core.nodes.xforms.local_rotation_axes import (
    hide_items_local_axes)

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


@undoable
def add_cancel_null(
        item: Transform, cancel_attrs=('t',),
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION):
    """Add a cancel null as parent of the given item."""
    check_type(item, Transform, 'item')
    root_null = None
    # root_null = add_null(item, 'root_null')
    root_null = add_null(item, extra_part='root',
                         naming_convention=naming_convention)

    # cancel_null = add_null(item, 'cancel_null')
    cancel_null = add_null(item, extra_part='cancel',
                           naming_convention=naming_convention)
    LOGGER.debug(f'cancel_null: {cancel_null}')

    LOGGER.debug(f'{SPACE}connecting {len(cancel_attrs)} attrs...')
    for attr in cancel_attrs:
        LOGGER.debug(f'{SPACE * 2}- {attr}')

        # Create multiplyDivide -------------------------------------------
        md_name = root_null.replace('_null', '_cancel_md')
        md = pm.createNode(MayaDgType.MULTIPLY_DIVIDE.value, n=md_name)
        # md_input1 = '.'.join((md, 'input1'))
        # md_input2 = '.'.join((md, 'input2'))
        # md_output = '.'.join((md, 'output'))

        item_attr = PyNode(f'{item}.{attr}')
        cancel_attr = PyNode(f'{cancel_null}.{attr}')
        md.input2.set([-1, -1, -1])

        connect_attribute_lists([item_attr], [md.input1])
        connect_attribute_lists([md.output], [cancel_attr])
    return root_null


@undoable
def add_cancel_nulls(items, cancel_attrs=('t',)):
    """Add cancel nulls as parent of each given items."""
    root_nulls = []
    renamed_items = []
    for item in items:
        root_null = add_cancel_null(item, cancel_attrs=cancel_attrs)
        root_nulls.append(root_null)
        renamed_items.append(item)
    return root_nulls, renamed_items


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

        name = naming_convention.get_name(base_name, MayaXform.JOINT,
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


def get_shapeless_transforms(types=(TRANSFORM_TYPES[0])):
    transforms = pm.ls(typ=types, sn=True, long=True)
    shapeless_transforms = []
    for transform in transforms:
        if all([not transform.getShapes(),
                transform.type() in types,
                transform not in shapeless_transforms]):
            shapeless_transforms.append(transform)
    return shapeless_transforms


def delete_useless_duplicates():
    useless_duplicates = pm.ls('*skin1')
    if useless_duplicates:
        pm.delete(useless_duplicates)


def get_suffix_items(suffixes=('skin', 'grp', 'null', 'ribbonJnt')):
    return pm.ls([f'*_{_}' for _ in suffixes], type=['transform', 'joint'])


def lock_items(items_to_lock):
    for item in items_to_lock:
        for channel in ('t', 'r', 's'):
            for axis in ('x', 'y', 'z'):
                full_attr = pm.PyNode(f'{item}.{channel}{axis}')

                # if pm.lockNode(full_attr, q=True):
                if full_attr.get(lock=True):
                    continue
                else:
                    # pm.setAttr(full_attr, lock=True)
                    full_attr.set(lock=True)


def lock_rig(lock_by_suffix=True):
    """Lock Rig."""

    # Clean useless duplicates
    delete_useless_duplicates()

    # Hide items
    # items_to_hide = mc.ls('*_skin', sn=True)
    # exceptions = mc.ls('*_hand?_skin', sn=True)
    # for item in items_to_hide:
    #     if item not in exceptions:
    #         mc.setAttr('{}.v'.format(item), 0, keyable=False)

    # Lock items
    if lock_by_suffix:
        items_to_lock = get_suffix_items(('skin', 'grp', 'null', 'ribbonJnt'))
    else:
        items_to_lock = get_shapeless_transforms()

    # Hide Rotation Axes
    hide_items_local_axes(items_to_lock)
    lock_items(items_to_lock)

    # Set Joint Draw Style to None
    try:
        set_draw_style(pm.ls(type='joint'), JointDisplayModes.NONE)
    except Exception as e:
        print(e)

    # Hide Setup grp
    setup_grp = pm.PyNode('setup_grp')
    try:
        # mc.setAttr('.'.join([setup_grp, 'v']), 0)
        setup_grp.v.set(False)
    except Exception as e:
        print(e)

    # Delete items to delete
    to_delete_set = 'to_delete_set'
    try:
        items_to_delete = pm.sets(to_delete_set, q=True)
        pm.delete(items_to_delete)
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
    name = naming_convention.get_name(core_name, node_type, side=side)
    return pm.createNode(node_type, name)


