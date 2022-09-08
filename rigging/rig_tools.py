"""Rig Tools Module."""
from six import string_types
import pymel.core as pm
from smks_core.logging import LOGGER, SPACE, Indent
from smks_core.utils.maya import axes
from smks_core.utils.maya import create_items
from smks_core.utils.maya import decorators
from smks_core.utils.maya import display
from smks_core.utils.maya import rotate_orders
from smks_core.utils.maya import joints
from smks_core.utils.maya.lib import DEFAULT_SCALE, TRANSFORM_TYPES
from smks_core.utils.maya.lib import JOINT_DISPLAY_NONE
from smks_core.utils.maya import naming
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.rigging import attributes as rig_attributes
from smks_core.rigging import create
from smks_core.rigging import display as rig_display
from smks_core.rigging import DEFAULT_SIZE, RIG_MODES, DEFAULT_TRANSFORM_TYPE
from smks_core.rigging import DEFAULT_CONTROLLER
from smks_core.rigging import DEFAULT_AIM_AXIS
from smks_core.rigging import curve_tools
from smks_core.rigging import shapes_lib
from smks_core.utils.python.list_tools import get_s


def create_controller(
        shape_type,
        name='new_controller',
        suffix='anim',
        direction=(0, 1, 0),
        scale=(1, 1, 1),
        naming_convention=DEFAULT_NAMING_CONVENTION):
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
        item, naming_convention=DEFAULT_NAMING_CONVENTION,
        extra_part=''):
    """Add a null as a parent of the given item."""
    LOGGER.debug('item: {}'.format(item))

    valid_types = (pm.nt.Transform, pm.nt.Joint)
    if type(item) not in valid_types:
        # item = pm.PyNode(item)
        raise TypeError("Expected item of type {}, got '{}'".format(
            [_.__name__ for _ in valid_types], type(item)))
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

    smart_extra_part = '_'.join([_f for _f in [extra_part, type_part] if _f])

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
        naming_convention=DEFAULT_NAMING_CONVENTION):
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
    return radius if radius else DEFAULT_SIZE


def get_scale(item):
    return (get_radius(item), ) * 3


def parent_items(item, controller):
    LOGGER.debug("{}parenting item '{}' to controller '{}'...".format(
        SPACE * 3, item, controller))
    if type(item) in (tuple, list,):
        valid_types = string_types.extend([pm.nt.Transform, pm.nt.Joint])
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


def connect_items(item, controller, tolerance=0.0001):
    # Check if resetting item with a null is necessary-------------
    if not isinstance(tolerance, float):
        raise TypeError('Expected a tolerance of type float, got: {}'.format(
            type(tolerance)))
    reset_item = False
    for channel in 'trs':
        for axis in 'xyz':
            attr = pm.Attribute('{}.{}{}'.format(item, channel, axis))
            LOGGER.info('attr ({}): {}'.format(type(attr), attr))
            value = attr.get()
            LOGGER.info('value ({}): {}'.format(type(value), value))
            LOGGER.info('tolerance ({}): {}'.format(type(tolerance), tolerance))
            if not -tolerance <= value <= tolerance:
                LOGGER.debug(
                    "{}attr '{}' is not null ({}) and will be reset.".format(
                        SPACE * 4, attr, value))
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
                '{}.{}{}'.format(controller.nodeName(), attr, axis),
                '{}.{}{}'.format(item.nodeName(), attr, axis))
    # -------------------------------------------------------------


def get_parent(item, last_item, items, last_controller, indent=0):
    ind = Indent(indent)

    LOGGER.info('{}item: {}'.format(ind.nt(), item))
    LOGGER.info('{}last_item: {}'.format(ind.nt(), last_item))
    LOGGER.info('{}last_controller: {}'.format(ind.nt(), last_controller))

    item_parent = item.getParent()
    LOGGER.info("{}item_parent: '{}'".format(ind.nt(), item_parent))

    if last_controller and item_parent == last_item:
        LOGGER.info('last_controller: {}'.format(last_controller))
        parent = last_controller
        log = 'last_controller'
    elif item_parent not in items:
        parent = item_parent
        log = 'item_parent'
    elif item_parent is None:
        parent = None
        log = 'None'
    else:
        raise NameError('Unable to define proper parent for {}'.format(item))

    LOGGER.info("{}Using {} '{}' as parent...".format(ind.nt(), log, parent))
    return parent


@decorators.undoable
def rig_items(
        items,
        shape_preset=DEFAULT_CONTROLLER,
        add_nulls=True,
        base_name='',
        direction=DEFAULT_AIM_AXIS,
        scale=None,
        rig_mode=RIG_MODES[0],
        force_parent=None,
        auto_color=True,
        naming_convention=DEFAULT_NAMING_CONVENTION,
        reparent=True):
    """Add a controller on given item."""
    if rig_mode not in RIG_MODES:
        raise RuntimeError("'{}' is not a valid rig_mode.".format(rig_mode))
    if not items:
        raise RuntimeError('Expected a list of items to rig, got {}'.format(
            items))

    items_amount = len(items)
    LOGGER.debug('rigging {} item{}...'.format(items_amount, get_s(items)))

    controllers = []
    followers = []
    parents = []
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

        # Get Controller shape scale size ---------------------------------
        LOGGER.info('scale: {}'.format(scale))
        if scale is None:
            LOGGER.info('scale is None. Using default_scale {}'.format(
                DEFAULT_SCALE))
            scale = tuple(DEFAULT_SCALE)

        # scale = get_scale(item)
        if hasattr(item, 'radius'):
            LOGGER.info(
                'item \'{}\' has a radius attr that will be used as a scale.')
            radius_value = item.radius.get()
            LOGGER.info('radius_value: {}'.format(radius_value))
            scale = (radius_value, ) * 3
        else:
            LOGGER.warning('Given item \'{}\' has no radius attribute'.format(
                item))
        LOGGER.info('scale: {}'.format(scale))

        # Define core_name
        item_name = item.nodeName()
        # if base_name:
        #     core_name = base_name
        # else:
        #     # from item's name
        #     core_name = naming_convention.get_core_name(item_name)
        core_name = naming_convention.get_core_name(item_name)
        LOGGER.debug('core_name: {}'.format(core_name))

        # Get controller's parent (usually Last controller) -------------------
        parent = None
        if reparent:
            parent = get_parent(
                item, items[i - 1], items,
                controllers[-1] if controllers else None)
            parents.append(parent)

        # Get side from item's name through naming_convention -----------------
        side = naming_convention.get_side(item_name)
        LOGGER.debug('side: {}'.format(side))

        # Create controller ---------------------------------------------------
        controller = create.controller(
            core_name=core_name,
            matrix=matrix,
            naming_convention=naming_convention,
            parent=parent,
            # ref_transform=None,
            side=side,
            scale=scale,
            shape_direction=direction,
            shape_preset=shape_preset,
            transform_type=DEFAULT_TRANSFORM_TYPE
        )
        LOGGER.debug("{}controller: '{}'".format(SPACE * 2, controller))
        # -----------------------------------------------------------------

        nulls = []
        if add_nulls:
            null = add_null(controller)
            nulls.append(null)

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
            connect_items(item, controller)
        if 'point' in rig_mode:
            pm.pointConstraint(controller, item)
        if 'orient' in rig_mode:
            pm.orientConstraint(controller, item)
        if 'parent' in rig_mode:
            pm.parentConstraint(controller, item)
        long_list = pm.ls(item.shortName(), int=True)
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
    print(('locators: {}'.format(locators)))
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


def get_shapeless_transforms(types=(TRANSFORM_TYPES[0])):
    transforms = pm.ls(typ=types, sn=True, int=True)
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
        joints.set_draw_style(pm.ls(type='joint'), JOINT_DISPLAY_NONE)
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
    try:
        rotate_orders.set_rotate_orders(items)
    except Exception as e:
        LOGGER.warning('The following exception occured: {}'.format(str(e)))
        pass


def create_node(
        core_name, node_type, side=None,
        naming_convention=DEFAULT_NAMING_CONVENTION):
    return pm.createNode(
        node_type,
        naming_convention.get_name(core_name, node_type, side=side))
