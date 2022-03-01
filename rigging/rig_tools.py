"""Rig Tools Module."""
from __future__ import print_function

from smks_core.logging import LOGGER, SPACE
# import maya.cmds as mc
import pymel.core as pm
# from smks_core.utils.maya import attributes
from smks_core.utils.maya import axes
from smks_core.utils.maya import create_items
from smks_core.utils.maya import decorators
from smks_core.utils.maya import display
from smks_core.utils.maya import rotate_orders
# from smks_core.utils.maya import hierarchy
from smks_core.utils.maya import joints
from smks_core.utils.maya import lib as maya_lib
from smks_core.utils.maya import naming
from smks_core.rigging import attributes as rig_attributes
from smks_core.rigging import create
from smks_core.rigging import display as rig_display
from smks_core.rigging import lib
from smks_core.rigging import naming as rig_name
from smks_core.rigging import curve_tools
from smks_core.rigging import shapes_lib


# DEFAULT_NAMING_CONVENTION = rig_name.DEFAULT_NAMING_CONVENTION


def create_controller(
        shape_type,
        name='new_controller',
        suffix='anim',
        direction=(0, 1, 0),
        scale=(1, 1, 1),
        naming_convention=rig_name.DEFAULT_NAMING_CONVENTION):
    """Create Controller."""
    shapes_dicts = shapes_lib.get_shape_dicts(shape_type)

    curve_item = curve_tools.build_curve(
        {shape_type: shapes_dicts}, direction=direction, scale=scale,
        name=naming_convention.get_name(
            core_name=name,
            item_type='controller',
            side=naming_convention.get_side(name),
        ),
        suffix=suffix)

    LOGGER.debug('curve_item ({}): {}'.format(type(curve_item), curve_item))
    return curve_item


def add_null(
        item, naming_convention=rig_name.DEFAULT_NAMING_CONVENTION,
        extra_part=''):
    """Add a null as a parent of the given item."""
    LOGGER.debug('item: {}'.format(item))

    if type(item) not in (pm.nt.Transform, pm.nt.Joint):
        # item = pm.PyNode(item)
        raise TypeError("Unexpected item type {} on item '{}'".format(
            type(item), item))
    valid_types = (pm.nt.Transform, pm.nt.Joint)
    LOGGER.debug('valid_types: {}'.format(valid_types))
    if type(item) not in valid_types:
        raise RuntimeError('Expected item of type {}, got {}.'.format(
            valid_types, type(item)))
    LOGGER.debug('item: {}'.format(item))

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

    smart_extra_part = '_'.join(filter(None, [extra_part, type_part]))

    null_name = naming_convention.get_name(
        core_name=core_name,
        item_type='transform',
        side=naming_convention.get_side(item.nodeName()),
        # side=None,
        extra_part=smart_extra_part,
    )
    null_name = naming.resolve_name(null_name)
    LOGGER.debug('null_name: {}'.format(null_name))
    # -------------------------------------------------------------------------

    # Create null -------------------------------------------------------------
    new_null = pm.createNode('transform', n=null_name)
    LOGGER.debug('new_null: {}'.format(new_null))
    pm.xform(
        new_null, ws=True, matrix=pm.xform(item, q=True, ws=True, matrix=True))
    if item.getParent():
        pm.parent(new_null, item.getParent(), absolute=True)
    pm.parent(item, new_null)

    if item.type() == 'joint':
        for channel in ('r', 'jo'):
            for axis in 'xyz':
                attr = pm.Attribute(item + '.' + channel + axis)
                attr.set(0)

    LOGGER.debug('new_null: {}'.format(new_null))
    # -------------------------------------------------------------------------

    return new_null


@decorators.undoable
def add_nulls(items):
    """Add nulls as parent of each given items."""
    return [add_null(item) for item in items]


@decorators.undoable
def add_cancel_null(
        item, cancel_attrs=('t',),
        naming_convention=rig_name.DEFAULT_NAMING_CONVENTION):
    """Add a cancel null as parent of the given item."""
    LOGGER.debug('Adding cancel_null on item {}...'.format(item))
    root_null = None
    # root_null = add_null(item, 'root_null')
    LOGGER.debug('naming_convention: {}'.format(naming_convention))
    root_null = add_null(
        item, naming_convention=naming_convention, extra_part='root')
    LOGGER.debug('root_null: {}'.format(root_null))

    # cancel_null = add_null(item, 'cancel_null')
    cancel_null = add_null(
        item, naming_convention=naming_convention, extra_part='cancel')
    LOGGER.debug('cancel_null: {}'.format(cancel_null))

    LOGGER.debug('{}connecting {} attrs...'.format(SPACE, len(cancel_attrs)))
    for attr in cancel_attrs:
        LOGGER.debug('{}- {}'.format(SPACE * 2, attr))

        # Create multiplyDivide -------------------------------------------
        md_name = root_null.replace('_null', '_cancel_md')
        md = pm.createNode('multiplyDivide', n=md_name)
        # md_input1 = '.'.join((md, 'input1'))
        # md_input2 = '.'.join((md, 'input2'))
        # md_output = '.'.join((md, 'output'))

        item_attr = '{}.{}'.format(item, attr)
        cancel_attr = '{}.{}'.format(cancel_null, attr)

        md.input2.set([-1, -1, -1])

        rig_attributes.connect_attributes([item_attr], [md.input1])
        rig_attributes.connect_attributes([md.output], [cancel_attr])
    return root_null, item


@decorators.undoable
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


def get_radius(item, radius=None, decrease_ratio=0.6):
    #   Get join radius
    LOGGER.debug('{}'.format(item))
    LOGGER.debug('{}Looking for a radius attribute...'.format(SPACE))
    radius_attr = pm.Attribute('{}.radius'.format(item))
    LOGGER.debug('{}radius_attr: '.format(SPACE * 2, radius_attr))

    if pm.objExists(radius_attr):
        LOGGER.debug('{}radius_attr exists!'.format(SPACE * 3, radius_attr))
        radius = radius_attr.get() * pm.jointDisplayScale(q=True)
        LOGGER.debug('{}value: {}'.format(SPACE * 4, radius))
    else:
        LOGGER.debug('{}radius_attr does not exist.'.format(
            SPACE * 3, radius_attr))
    # if radius:
    #     LOGGER.debug('{}Multiplying radius by decrease_ratio ({})...'.format(
    #         SPACE * 2, decrease_ratio))
    #     radius = radius * .6
    LOGGER.debug('{}radius: {}'.format(SPACE * 4, radius))
    return radius if radius else lib.DEFAULT_SIZE


def get_scale(item):
    return (get_radius(item), ) * 3


def parent_items(item, controller):
    LOGGER.debug("{}parenting item '{}' to controller '{}'...".format(
        SPACE * 3, item, controller))
    if type(item) in (tuple, list,):
        valid_types = (str, unicode, pm.nt.Transform, pm.nt.Joint)
        raise TypeError(
            'Got item of unexpected type {}. Valid types are: {}'.format(
                type(item), valid_types))
    pm.parent(item, controller)
    for attr in ('r', 'jo'):
        for axis in 'xyz':
            try:
                full_attr = pm.Attribute('{}.{}{}'.format(item, attr, axis))
                full_attr.set(0)
            except pm.MayaAttributeError as e:
                LOGGER.warning(e)
            # pm.setAttr('{}.{}{}'.format(item, attr, axis), 0)


def connect_items(item, item_short, controller, tolerance=0.0001):
    # Check if resetting item with a null is necessary-------------
    reset_item = False
    for channel in 'trs':
        for axis in 'xyz':
            attr = pm.Attribute('{}.{}{}'.format(item, channel, axis))
            if not -1 * tolerance <= attr.get() <= tolerance:
                LOGGER.debug(
                    "{}attr '{}' is not null ({}) and will be reset.".format(
                        SPACE * 4, attr, attr.get()))
                reset_item = True
    if reset_item:
        LOGGER.debug("Adding null to item '{}'...".format(item))
        item_null = add_null(item)
        LOGGER.debug("{}Added item_null: '{}'".format(SPACE, item_null))
    # -------------------------------------------------------------

    # Connect Attributes ------------------------------------------
    LOGGER.debug("Connecting attributes...")
    for attr in 'trs':
        # translate, rotate, scale
        for axis in 'xyz':
            pm.connectAttr(
                '{}.{}{}'.format(controller.shortName(), attr, axis),
                '{}.{}{}'.format(item.shortName(), attr, axis))
    # -------------------------------------------------------------


# def rig_items_undoable(
#         items,
#         shape_preset=lib.DEFAULT_CONTROLLER,
#         add_nulls=True,
#         base_name='',
#         direction=lib.DEFAULT_DIRECTION,
#         scale=None,
#         rig_mode=lib.RIG_MODES[0],
#         force_parent=None):
#     rig_items(
#         items,
#         shape_preset=shape_preset,
#         add_nulls=add_nulls,
#         base_name=base_name,
#         direction=direction,
#         scale=scale,
#         rig_mode=rig_mode,
#         force_parent=force_parent)

@decorators.undoable
def rig_items(
        items,
        shape_preset=lib.DEFAULT_CONTROLLER,
        add_nulls=True,
        base_name='',
        direction=lib.DEFAULT_DIRECTION,
        scale=None,
        rig_mode=lib.RIG_MODES[0],
        force_parent=None,
        auto_color=True,
        naming_convention=rig_name.DEFAULT_NAMING_CONVENTION):
    """Add a controller on given item."""
    if rig_mode not in lib.RIG_MODES:
        raise RuntimeError("'{}' is not a valid rig_mode.".format(rig_mode))
    if not items:
        raise RuntimeError("You need to provide at least one item to rig.")

    LOGGER.debug('rigging {} items...'.format(len(items)))

    controllers = []
    followers = []
    item_parents = []
    LOGGER.debug("{}items: '{}'".format(SPACE, items))
    for item in items:
        LOGGER.debug('{}- {}'.format(SPACE * 2, item))
    LOGGER.debug("{}direction: '{}'".format(SPACE, direction))

    # return controllers
    LOGGER.debug('{}Creating controllers...'.format(SPACE))
    for i, item in enumerate(items):
        LOGGER.debug('{}- {}'.format(SPACE, item))

        # Get Matrix ------------------------------------------------------
        matrix = pm.xform(item, query=True, ws=True, matrix=True)
        LOGGER.debug("{}matrix: '{}'".format(SPACE * 2, matrix))
        # -----------------------------------------------------------------

        # Get Parent ------------------------------------------------------
        # item_parent = hierarchy.get_parent(item, force_parent=force_parent)
        item_parent = item.getParent()
        LOGGER.debug("{}item_parent: '{}'".format(SPACE * 2, item_parent))
        item_parents.append(item_parent)
        # -----------------------------------------------------------------

        # Get Controller shape scale size ---------------------------------
        LOGGER.debug('scale: {}'.format(scale))
        if scale is None:
            scale = tuple(maya_lib.DEFAULT_SCALE)

        # scale = get_scale(item)
        if hasattr(item, 'radius'):
            scale = (item.radius, ) * 3
        else:
            LOGGER.warning('Given item \'{}\' has no radius attribute'.format(
                item))
        LOGGER.debug('scale: {}'.format(scale))

        # Create controller -----------------------------------------------

        # Define core_name
        if base_name:
            core_name = base_name
        else:
            # from item's name
            core_name = naming_convention.get_core_name(item)
        # Define side from item's name
        side = naming_convention.get_side(item)

        # Define controller name using naming convention
        # Create controller_name from item's name
        # if base_name:
        #     controller_name = '{}_{}'.format(base_name, str(i + 1))
        # item_short = naming.get_item_short_name(item)
        # controller_name = item_short.replace('_skin', '')
        # if controller_name == item_short:
        #     controller_name = controller_name.replace('_jnt', '')
        # anim_suffix = 'anim'
        # controller_name = '{}_{}'.format(controller_name, anim_suffix)
        controller_name = naming_convention.get_name(
            core_name=core_name,
            item_type='controller',
            side=side,
            extra_part='')
        LOGGER.debug(
            "{}controller_name: '{}'".format(SPACE * 2, controller_name))

        # Create controller
        controller = create.create_preset_curve(
            shape_preset=shape_preset,
            transform_type=lib.DEFAULT_TRANSFORM_TYPE,
            shape_direction=direction,
            scale=scale,
            name=controller_name)
        LOGGER.debug("{}controller: '{}'".format(SPACE * 2, controller))

        # Set controller Xform matrix -------------------------------------
        pm.xform(controller, ws=True, matrix=matrix)
        # -----------------------------------------------------------------

        # Parent Controller to Last controller ----------------------------
        reparent = True
        if reparent and item_parent:
            last_item_short = naming.get_item_short_name(items[i - 1])
            LOGGER.debug(
                "{}item_parent '{}' is declared.".format(
                    SPACE * 2, item_parent))
            LOGGER.debug(
                '{}controllers: {}'.format(SPACE * 2, controllers))
            LOGGER.debug(
                '{}item_parent: {}'.format(SPACE * 2, item_parent))
            LOGGER.debug(
                '{}last_item_short: {}'.format(SPACE * 2, last_item_short))
            if controllers and item_parent == last_item_short:
                LOGGER.debug(
                    "{}parenting controller '{}' to last controller '{}'"
                    "...".format(SPACE * 3, controller, controllers[-1]))
                pm.parent(controller, controllers[-1])
            else:
                if item_parent not in items:
                    LOGGER.debug(
                        "{}parenting controller '{}' to item_parent '{}'"
                        "...".format(SPACE * 3, controller, item_parent))
                    pm.parent(controller, item_parent)
        # -----------------------------------------------------------------

        nulls = []
        if add_nulls:
            null = add_null(controller)
            nulls.append(null)
        # else:
        #     if controllers:
        #         LOGGER.debug(
        #             'Parenting {} to {}...'.format(
        #                 controller, controllers[-1]))
        #         try:
        #             controller = mc.parent(controller, controllers[-1])[0]
        #         except Exception as e:
        #             LOGGER.debug(e)

        controllers.append(controller)

    if len(items) != len(controllers):
        raise IndexError(
            'items ({}) and controllers ({}) have different indexes'.format(
                len(items), len(controllers)))

    for i, item in enumerate(items):
        # item_short = naming.get_item_short_name(item)
        # item_short = item.shortName()
        if len(pm.ls(item.shortName())) > 1:
            raise NameError("More than one item has short name: '{}'".format(
                item.shortName()))
        controller = controllers[i]
        if 'hierarchy' in rig_mode:
            parent_items(item, controller)
        if 'connection' in rig_mode:
            connect_items(item, item.shortName(), controller)
        if 'point' in rig_mode:
            pm.pointConstraint(controller, item)
        if 'orient' in rig_mode:
            pm.orientConstraint(controller, item)
        if 'parent' in rig_mode:
            pm.parentConstraint(controller, item)
        long_list = pm.ls(item.shortName(), long=True)
        if len(long_list) != 1:
            raise RuntimeError(
                'More than one item long name found for name: {}'.format(
                    item.shortName()))
        item_long = long_list[0]
        followers.append(item_long)

    LOGGER.debug("controllers: '{}'".format(controllers))
    if auto_color and controllers:
        LOGGER.debug('Applying auto color on {} controllers...'.format(
            len(controllers)))
        rig_display.set_auto_color(controllers)

    return controllers
    # return controllers, followers


def joints_from_cvs(long_name_curve, parent=False):
    """
    joints_from_cvs.

    Create a join chain with one joint per control vertex on the input crv.
    """
    LOGGER.debug('long_name_curve: {}'.format(long_name_curve))
    if not pm.objExists(long_name_curve):
        raise RuntimeError('Given curve does not exist.')

    curve = long_name_curve.split('|')[-1]
    LOGGER.debug('curve: {}'.format(curve))

    joints = []
    cvs = pm.ls('{}.cv[*]'.format(curve), flatten=True)
    pm.select(clear=True)
    for i, cv in enumerate(cvs):
        position = pm.xform(cv, q=True, ws=True, t=True)
        if not parent:
            pm.select(clear=True)
        joint = pm.joint(p=position, name='{}_{}_skin'.format(curve, i))
        joints.append(joint)

    LOGGER.debug('joints:')
    for joint in joints:
        LOGGER.debug('{}- {}'.format(SPACE, joint))
    return joints


def rig_curve(
        long_name_curve,
        shape_preset=lib.DEFAULT_CONTROLLER,
        add_nulls=True,
        base_name='',
        direction=lib.DEFAULT_DIRECTION,
        scale=None,
        rig_mode=lib.RIG_MODES[0],
        force_parent=None,
        auto_color=True,
        naming_convention=rig_name.DEFAULT_NAMING_CONVENTION):
    """
    Rig Curve.

    Create controllers for each control vertex of the input crv.
    """
    joints = joints_from_cvs(long_name_curve)
    if not joints:
        raise RuntimeError(
            'No joints could be created from long_name_curve {}'.format(
                long_name_curve))
    rig_items(
        joints,
        shape_preset=shape_preset,
        add_nulls=add_nulls,
        base_name=base_name,
        direction=direction,
        scale=scale,
        rig_mode=rig_mode,
        force_parent=force_parent,
        auto_color=auto_color,
        naming_convention=naming_convention
    )


def create_snapped_controller():
    """Create Snapped Controller."""
    locators = create_items.create_snapped_locators()
    print('locators: {}'.format(locators))
    if locators:
        for locator in locators:
            controller = create_controller(
                'LocatorThick',
                name=locator,
                suffix='anim',
                direction=(0, 1, 0),
                scale=(1, 1, 1))
            pm.parent(controller, locator, relative=True)
            display.set_color(controller, 'light blue')
    return locators


def clean_rig():
    """Clean Auto Rig from useless items."""
    LOGGER.debug('Cleaning rig...')

    LOGGER.debug('{}Deleting items:'.format(SPACE))
    # Remove skin1
    for part in ('arm', 'hand'):
        items_to_remove = pm.ls('?_{}_skin1'.format(part))
        try:
            LOGGER.debug(
                '{}- ({}) {}'.format(
                    SPACE * 2, len(items_to_remove), items_to_remove))
            pm.delete(items_to_remove)
        except Exception as e:
            print(e)


def get_shapeless_transforms(types=(maya_lib.TRANSFORM_TYPES[0])):
    transforms = pm.ls(typ=types, sn=True, long=True)
    shapeless_transforms = []
    for transform in transforms:
        if all([
                not transform.getShapes(), transform.type() in types,
                transform not in shapeless_transforms]):
            LOGGER.debug(
                "Found shapeless transform: '{}'".format(transform))
            shapeless_transforms.append(transform)
    LOGGER.debug(
        "Found {} shapeless transforms".format(len(shapeless_transforms)))
    return shapeless_transforms


def delete_useless_duplicates():
    useless_duplicates = pm.ls('*skin1')
    if useless_duplicates:
        LOGGER.debug('Deleting {} useless duplicates..'.format(
            len(useless_duplicates)))
        pm.delete(useless_duplicates)


def get_suffix_items(suffixes=('skin', 'grp', 'null', 'ribbonJnt')):
    return pm.ls(
        ['*_{}'.format(_) for _ in suffixes], type=['transform', 'joint'])


def lock_items(items_to_lock):
    for item in items_to_lock:
        LOGGER.debug('{}item: {}'.format(SPACE, item))
        for channel in ('t', 'r', 's'):
            LOGGER.debug('{}channel: {}'.format(SPACE * 2, channel))
            for axis in ('x', 'y', 'z'):
                full_attr = pm.PyNode('{}.{}{}'.format(item, channel, axis))
                LOGGER.debug("{}Locking full_attr: '{}'...".format(
                    SPACE * 3, full_attr))
                # if pm.lockNode(full_attr, q=True):
                if full_attr.get(lock=True):
                    LOGGER.debug(
                        "{}Is already locked.".format(SPACE * 4, full_attr))
                else:
                    # pm.setAttr(full_attr, lock=True)
                    full_attr.set(lock=True)


def lock_rig(lock_by_suffix=True):
    """Lock Rig."""
    LOGGER.debug('Locking rig...')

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

    LOGGER.debug('items_to_lock:')
    for item in items_to_lock:
        LOGGER.debug('{}- {}'.format(SPACE, item))

    # Hide Rotation Axes
    axes.hide_items_local_axes(items_to_lock)
    lock_items(items_to_lock)

    # Set Joint Draw Style to None
    try:
        joints.set_draw_style(pm.ls(type='joint'), maya_lib.JOINT_DISPLAY_NONE)
    except Exception as e:
        print(e)

    # Hide Setup grp
    setup_grp = 'setup_grp'
    try:
        LOGGER.debug("Setting '{}' visibility off...".format(setup_grp))
        # mc.setAttr('.'.join([setup_grp, 'v']), 0)
        setup_grp.v.set(False)
    except Exception as e:
        print(e)

    # Delete items to delete
    to_delete_set = 'to_delete_set'
    try:
        items_to_delete = pm.sets(to_delete_set, q=True)
        LOGGER.debug("Deleting member items '{}'...".format(to_delete_set))
        pm.delete(items_to_delete)
    except Exception as e:
        print(e)

    LOGGER.debug('{}Rig has been successfully Locked!'.format(SPACE))


def get_controllers():
    return pm.ls('*anim', '*:*anim', type='transform')


def set_rotate_orders(items=None):
    """
    Set items rotate order settable and visible in the channel box but
    non-keyable.
    """
    if items is None:
        items = get_controllers()
    rotate_orders.set_rotate_orders(items)


def create_node(
        core_name, node_type, side=None,
        naming_convention=rig_name.DEFAULT_NAMING_CONVENTION):
    return pm.createNode(
        node_type,
        naming_convention.get_name(core_name, node_type, side=side))
