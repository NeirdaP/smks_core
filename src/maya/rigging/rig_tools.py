"""Rig Tools Module."""
from pymel.core import PyNode
from six import string_types

import pymel.core as pm

from smks_core.src.logging import LOGGER, SPACE
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.naming_conventions.naming_convention import (
    NamingConvention)

from smks_core.src.maya.nodes.xforms.joints.constants import JointDisplayModes
from smks_core.src.maya.nodes.xforms.local_rotation_axes import hide_items_local_axes

from smks_core.src.maya.create_items import create_snapped_locators

from smks_core.src.maya.decorators import undoable

from smks_core.src.maya.display import set_color
from smks_core.src.maya.naming_conventions.sides import SideName
from smks_core.src.maya.nodes.types.enums import MayaDgType
from smks_core.src.maya.nodes.shapes.presets.controller import (
    ShapePresetController)

from smks_core.src.maya.nodes.xforms.joints.joints import set_draw_style
from smks_core.src.maya.nodes.naming.tools import resolve_name

from smks_core.src.maya.rigging.constants import (RIG_MODES, DEFAULT_AIM_AXIS,
                                                  DEFAULT_TRANSFORM_TYPE,
                                                  DEFAULT_CONTROLLER)
from smks_core.src.maya.nodes.attributes.connections import connect_attribute_lists
from smks_core.src.maya.nodes.create.dag import  (create_controller as
                                              _create_controller)
from smks_core.src.maya.rigging.curve_tools import build_curve
from smks_core.src.maya.rigging.display import set_auto_color

from smks_core.src.maya.nodes.xforms.rotate_orders import (set_rotate_orders as
                                          _set_rotate_orders)

from smks_core.src.maya.nodes.xforms.cmds import TRANSFORM_TYPES
from smks_core.src.maya.nodes.xforms.constants import DEFAULT_SCALE


def create_controller(shape_type, name='new_controller', suffix='anim',
                      direction=(0, 1, 0), scale=(1, 1, 1),
                      naming_convention=DEFAULT_NAMING_CONVENTION):
    """Create Controller."""
    shape_preset_controller = ShapePresetController()
    shapes_dicts = shape_preset_controller.get_shape_dicts(shape_type)

    name = naming_convention.get_name(core_name=name, item_type='controller',
                                      side=naming_convention.get_side_from_name(name))
    curve_item = build_curve({shape_type: shapes_dicts},
                             direction=direction,
                             scale=scale,
                             name=name,
                             suffix=suffix)
    return curve_item


def add_null(item, naming_convention=DEFAULT_NAMING_CONVENTION,
             extra_part='', ignore_connected_attrs=False):
    """
    Add a null as a parent of the given item.
    :param item:
    :param naming_convention:
    :param extra_part:
    :param ignore_connected_attrs: set to true if you want to ignore
    attributes sans cannot be reset (locked or connected attributes) during the
    function.
    :return:
    """

    valid_types = (pm.nt.Transform, pm.nt.Joint)
    if type(item) not in valid_types:
        # item = pm.PyNode(item)
        raise TypeError(f"Expected item of type "
                        f"{[_.__name__ for _ in valid_types]}, "
                        f"got '{type(item)}'.")
    valid_types = (pm.nt.Transform, pm.nt.Joint)
    if type(item) not in valid_types:
        raise RuntimeError(f'Expected item of type {valid_types}, got '
                           f'{type(item)}.')

    # Get parent_name ---------------------------------------------------------
    # parent_name = ''
    # parents = mc.listRelatives(item, parent=True)
    # if item.getParent():
    #     parent_name = parents[0]
    # LOGGER.debug('parent_name: {}'.format(parent_name))
    # -------------------------------------------------------------------------

    # Get null_name -----------------------------------------------------------
    # core_name = naming.resolve_name(item.nodeName())
    core_name = naming_convention.get_core_name(item.nodeName())
    LOGGER.debug('core_name: {}'.format(core_name))

    type_part = naming_convention.get_type_part(item.nodeName())
    LOGGER.debug('type_part: {}'.format(type_part))

    smart_extra_part = '_'.join([_f for _f in [extra_part, type_part] if _f])

    null_name = naming_convention.get_name(
        core_name=core_name,
        item_type='null',
        side=naming_convention.get_side_from_name(item.nodeName()),
        # side=None,
        extra_part=smart_extra_part)
    null_name = resolve_name(null_name)
    LOGGER.debug('null_name: {}'.format(null_name))
    # -------------------------------------------------------------------------

    # Create null -------------------------------------------------------------
    new_null = pm.createNode('transform', n=null_name)
    LOGGER.debug(f'new_null: {new_null}')
    pm.xform(
        new_null, ws=True, matrix=pm.xform(item, q=True, ws=True, matrix=True))
    if item.getParent():
        pm.parent(new_null, item.getParent(), absolute=True)
    pm.parent(item, new_null)

    if item.type() == 'joint':
        for channel in ('r', 'jo'):
            for axis in 'xyz':
                attr = pm.PyNode(f'{item}.{channel}{axis}')
                try:
                    attr.set(0)
                except RuntimeError as e:
                    if not ignore_connected_attrs:
                        raise e

    LOGGER.debug('new_null: {}'.format(new_null))
    # -------------------------------------------------------------------------

    return new_null


@undoable
def add_nulls(items, *args, **kwargs):
    """Add nulls as parent of each given items."""
    return [add_null(item, *args, **kwargs) for item in items]


@undoable
def add_cancel_null(item, cancel_attrs=('t',),
                    naming_convention=DEFAULT_NAMING_CONVENTION):
    """Add a cancel null as parent of the given item."""
    LOGGER.debug('Adding cancel_null on item {}...'.format(item))
    root_null = None
    # root_null = add_null(item, 'root_null')
    LOGGER.debug('naming_convention: {}'.format(naming_convention))
    root_null = add_null(item, naming_convention=naming_convention,
                         extra_part='root')
    LOGGER.debug('root_null: {}'.format(root_null))

    # cancel_null = add_null(item, 'cancel_null')
    cancel_null = add_null(item, naming_convention=naming_convention,
                           extra_part='cancel')
    LOGGER.debug('cancel_null: {}'.format(cancel_null))

    LOGGER.debug(f'{SPACE}connecting {len(cancel_attrs)} attrs...')
    for attr in cancel_attrs:
        LOGGER.debug(f'{SPACE * 2}- {attr}')

        # Create multiplyDivide -------------------------------------------
        md_name = root_null.replace('_null', '_cancel_md')
        md = pm.createNode('multiplyDivide', n=md_name)
        # md_input1 = '.'.join((md, 'input1'))
        # md_input2 = '.'.join((md, 'input2'))
        # md_output = '.'.join((md, 'output'))

        item_attr = '{}.{}'.format(item, attr)
        cancel_attr = '{}.{}'.format(cancel_null, attr)

        md.input2.set([-1, -1, -1])

        connect_attribute_lists([item_attr], [md.input1])
        connect_attribute_lists([md.output], [cancel_attr])
    return root_null, item


@undoable
def add_cancel_nulls(items, cancel_attrs=('t',)):
    """Add cancel nulls as parent of each given items."""
    root_nulls = []
    renamed_items = []
    for item in items:
        root_null, item = add_cancel_null(item, cancel_attrs=cancel_attrs)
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


def get_item_scale(item, scale=None, min_scale_value=0.1):
    """
    Return a scale base on given item's radius attribute. If item has no such
    attribute, then returns any given optional scale value, and if None, then
    returns the DEFAULT_SCALE constant value.
    :param item: item to get scale from
    :type item: pm.Transform, pm.Joint
    :param scale: optional scale value returned if item has no radius
    attribute. If None, then the DEFAULT_SCALE constant value will be returned.
    :type scale: float
    :param min_scale_value: minimum scale value, returned if scale is inferior
    :type min_scale_value: float
    :return: strictly positive and uniform three axes scale value
    :rtype: (float, float, float)
    """
    try:
        scale = item.radius.get() * pm.jointDisplayScale(q=True)
    except AttributeError as e:
        LOGGER.warning(str(e))
        if scale is None:
            scale = DEFAULT_SCALE
        else:
            LOGGER.warning(f'Using given optional scale value: {scale}')

    if scale <= min_scale_value:
        LOGGER.warning(f'Expected a scale value superior to {min_scale_value}'
                       f', got {scale}.')
        scale = min_scale_value
    return (scale, ) * 3


def parent_items(item, controller):
    if type(item) in (tuple, list,):
        valid_types = string_types.extend([pm.nt.Transform, pm.nt.Joint])
        raise TypeError(f'Got item of unexpected type {type(item)}. Valid '
                        f'types are: {valid_types}')
    pm.parent(item, controller)
    for attr in ('r', 'jo'):
        for axis in 'xyz':
            try:
                full_attr = pm.PyNode(f'{item}.{attr}{axis}')
                full_attr.set(0)
            except pm.MayaAttributeError as e:
                LOGGER.warning(e)


def connect_items(item, controller, tolerance=0.0001):
    # Check if resetting item with a null is necessary-------------
    if not isinstance(tolerance, float):
        raise TypeError('Expected a tolerance of type float, got: {}'.format(
            type(tolerance)))
    reset_item = False
    for channel in 'trs':
        for axis in 'xyz':
            attr = pm.PyNode(f'{item}.{channel}{axis}')
            value = attr.get()
            if not -tolerance <= value <= tolerance:
                reset_item = True
    if reset_item:
        add_null(item)

    for attr in 'trs':
        for axis in 'xyz':
            source = f'{controller.nodeName()}.{attr}{axis}'
            destination = f'{item.nodeName()}.{attr}{axis}'
            LOGGER.info(f'Connecting {source} -> {destination}')
            pm.connectAttr(source, destination)


def get_parent(item, last_item, items, last_controller):
    LOGGER.info('Getting best parent for ')
    item_parent = item.getParent()
    if last_controller and item_parent == last_item:
        parent = last_controller
    elif item_parent not in items:
        parent = item_parent
    elif item_parent is None:
        parent = None
    else:
        raise NameError(f'Expected parent, got: {item_parent}.')
        # raise NameError(f'Unable to define proper parent for {item}')
    return parent


def get_controller_parent(item, controller_parents, parent, reparent):
    if reparent:
        item_parent = item.getParent()
        if item_parent:
            return controller_parents.get(item_parent.name())
        if not parent:
            return item_parent
    return None


@undoable
def rig_items(items,
              shape_preset=DEFAULT_CONTROLLER,
              add_nulls=True,
              direction=DEFAULT_AIM_AXIS,
              scale=None,
              rig_mode=RIG_MODES[0],
              auto_color=True,
              naming_convention=DEFAULT_NAMING_CONVENTION,
              reparent=True):
    """Add a controller on given item."""
    if rig_mode not in RIG_MODES:
        raise RuntimeError(f"'{rig_mode}' is not a valid rig_mode.")
    if not items:
        raise RuntimeError(f'Expected a list of items to rig, got {items}')

    controllers = []
    followers = []
    controller_parents = {}
    parent = None

    # return controllers
    for i, item in enumerate(items):
        matrix = pm.xform(item, query=True, ws=True, matrix=True)
        scale = get_item_scale(item, scale=scale)

        # Define core_name
        item_name = item.nodeName()
        core_name = naming_convention.get_core_name(item_name)

        # Get controller's parent (usually Last controller) -------------------
        parent = get_controller_parent(item, controller_parents, parent,
                                       reparent)

        # Get side from item's name through naming_convention -----------------
        side = naming_convention.get_side_from_name(item_name)

        # Create controller ---------------------------------------------------
        controller = _create_controller(core_name=core_name,
                                        matrix=matrix,
                                        naming_convention=naming_convention,
                                        parent=parent,
                                        side=side, scale=scale,
                                        shape_direction=direction,
                                        shape_preset=shape_preset,
                                        transform_type=DEFAULT_TRANSFORM_TYPE)
        controller_parents[item.name()] = controller
        # -----------------------------------------------------------------

        nulls = []
        if add_nulls:
            null = add_null(controller)
            nulls.append(null)

        controllers.append(controller)

    if len(items) != len(controllers):
        raise IndexError(f'items ({len(items)}) and controllers '
                         f'({len(controllers)}) have different indexes.')

    for i, item in enumerate(items):
        # item_short = naming.get_item_short_name(item)
        # item_short = item.shortName()
        if len(pm.ls(item.shortName())) > 1:
            raise NameError(f"More than one item has short name: "
                            f"'{item.shortName()}'")
        controller = controllers[i]
        if 'hierarchy' in rig_mode:
            parent_items(item, controller)
        if 'connection' in rig_mode:
            connect_items(item, controller)
        if 'point' in rig_mode:
            pm.pointConstraint(controller, item)
        if 'orient' in rig_mode:
            pm.orientConstraint(controller, item)
        if 'parent' in rig_mode:
            pm.parentConstraint(controller, item)
        long_list = pm.ls(item.shortName(), long=True)
        if len(long_list) != 1:
            raise RuntimeError(f'More than one item long name found for name: '
                               f'{item.shortName()}')
        item_long = long_list[0]
        followers.append(item_long)

    if auto_color and controllers:
        set_auto_color(controllers)

    return controllers
    # return controllers, followers


def joints_from_cvs(long_name_curve, parent=False):
    """
    joints_from_cvs.

    Create a join chain with one joint per control vertex on the input crv.
    """
    if not pm.objExists(long_name_curve):
        raise RuntimeError('Given curve does not exist.')

    curve = long_name_curve.split('|')[-1]

    joints = []
    cvs = pm.ls(f'{curve}.cv[*]', flatten=True)
    pm.select(clear=True)
    for i, cv in enumerate(cvs):
        position = pm.xform(cv, q=True, ws=True, t=True)
        if not parent:
            pm.select(clear=True)
        joint = pm.joint(p=position, name=f'{curve}_{i}_skin')
        joints.append(joint)

    return joints


def rig_curve(
        long_name_curve,
        shape_preset=DEFAULT_CONTROLLER,
        add_nulls=True,
        base_name='',
        direction=DEFAULT_AIM_AXIS,
        scale=None,
        rig_mode=RIG_MODES[0],
        force_parent=None,
        auto_color=True,
        naming_convention=DEFAULT_NAMING_CONVENTION):
    """
    Rig Curve.

    Create controllers for each control vertex of the input crv.
    """
    joints = joints_from_cvs(long_name_curve)
    if not joints:
        raise RuntimeError(f'No joints could be created from long_name_curve '
                           f'{long_name_curve}.')
    rig_items(joints,
              shape_preset=shape_preset,
              add_nulls=add_nulls,
              base_name=base_name,
              direction=direction,
              scale=scale,
              rig_mode=rig_mode,
              force_parent=force_parent,
              auto_color=auto_color,
              naming_convention=naming_convention)


def create_snapped_controller():
    """Create Snapped Controller."""
    locators = create_snapped_locators()
    if locators:
        for locator in locators:
            controller = create_controller('LocatorThick',
                                            name=locator,
                                            suffix='anim',
                                            direction=(0, 1, 0),
                                            scale=(1, 1, 1))
            pm.parent(controller, locator, relative=True)
            set_color(controller, 'light blue')
    return locators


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
        naming_convention: NamingConvention=DEFAULT_NAMING_CONVENTION) \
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
