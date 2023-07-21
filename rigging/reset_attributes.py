"""Reset Attributes."""
import smks_core.utils.maya.attributes.add
from smks_core.logging import LOGGER, Indent
import traceback
import maya.cmds as mc
import pymel.core as pm
import ast
from smks_core.utils.maya import attributes
from smks_core.utils.maya import decorators
from smks_core.utils.maya.attributes import XFORM_ATTRIBUTES
from smks_core.utils.maya.animation import ANIM_CURVE_TYPES
from smks_core.rigging import NON_RESETABLE_ATTRIBUTE_TYPES
from smks_core.rigging import PM_NON_RESETABLE_ATTRIBUTE_TYPES
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.rigging import naming
from smks_core.rigging import exceptions as rig_exceptions
from smks_core.rigging import connections as rig_connections
from smks_core.utils.maya import pymel_tools


# DEFAULT_NAMING_CONVENTION = naming.DEFAULT_NAMING_CONVENTION
RESET_ATTR_NAME = naming.get_reset_attr_name()


STORE_TABLE = {
    'translateX': 'tx',
    'translateY': 'ty',
    'translateZ': 'tz',
    'rotateX': 'rx',
    'rotateY': 'ry',
    'rotateZ': 'rz',
    'scaleX': 'sx',
    'scaleY': 'sy',
    'scaleZ': 'sz',
}
DV_TABLE = {
    'tx': 0.0,
    'ty': 0.0,
    'tz': 0.0,
    'rx': 0.0,
    'ry': 0.0,
    'rz': 0.0,
    'sx': 1.0,
    'sy': 1.0,
    'sz': 1.0,
    'v': True,
}


def add_resetAttribut(listObj=[], indent=0):
    """
    Add Reset Attribut Feature.

    :param listObj: list of items to reset
    """
    ind = Indent(indent)
    if not listObj:
        listObj = mc.ls(sl=True)

    for obj in listObj:
        LOGGER.debug('{}Object: {}'.format(ind.nt(3), obj))

        # List all keyable attributs
        LOGGER.debug('{}List all keyable attributes...'.format(ind.nt(3)))
        all_attr = mc.listAttr(obj, k=True, u=True, se=True)
        if all_attr:
            for attr in all_attr:
                LOGGER.debug('{}{}'.format(ind.nt(5), attr))

            # Remove attribut in use and vector attributs
            LOGGER.debug('{}Looking for attributes to ignore...'.format(
                ind.nt(4)))
            valid_attrs = []
            ignored_types = ['double3', 'string', 'float3']
            for attribut in all_attr:
                full_attr = '{}.{}'.format(obj, attribut)
                try:
                    # get attribut's input connections
                    input_connections = mc.listConnections(
                        full_attr, d=False, s=True)
                    connections_amount = 0
                    if input_connections:
                        connections_amount = len(input_connections)
                    # get attribute's type
                    typeAt = mc.getAttr(full_attr, type=True)

                    LOGGER.debug(
                        '{}Attribute: {} (type: {}) (connections: {})'.format(
                            ind.nt(6), attribut, typeAt, connections_amount))
                    if input_connections:
                        LOGGER.debug(
                            '{}has input connections and will be ignored'
                            .format(ind.nt(7), attribut))
                    if typeAt in ignored_types:
                        LOGGER.debug(
                            '{}is a {} attribute and will be ignored'.format(
                                ind.nt(7), attribut, typeAt))

                    if input_connections or typeAt in ignored_types:
                        LOGGER.debug(
                            '{}Ignoring {}.'.format(ind.nt(7), attribut))
                    else:
                        LOGGER.debug(
                            '{}is a valid attribute.'
                            .format(ind.nt(7), attribut))
                        valid_attrs.append(attribut)
                except Exception:
                    traceback.print_exc()

            if not valid_attrs:
                LOGGER.debug(
                    '{}No valid attribute could be found on {}.'.format(
                        ind.nt(5), obj))
                return

            LOGGER.debug('{}List of valid attributes of {}...'.format(
                ind.nt(4), obj))
            for valid_attr in valid_attrs:
                LOGGER.debug('{}'.format(ind.nt(5), valid_attr))

            # Create dictionnary
            LOGGER.debug('{}Creating dictionnary...'.format(ind.nt(4)))
            d_attr = {}
            for attr in valid_attrs:
                LOGGER.debug('{}attr: {}'.format(ind.nt(5), attr))

                full_attr_name = '{}.{}'.format(obj, attr)
                LOGGER.debug(
                    '{}full_attr_name: {}'
                    .format(ind.nt(5), full_attr_name))

                value_rst = round(mc.getAttr(full_attr_name), 4)
                d_attr[attr] = value_rst

            rstAt_val = str(d_attr)

            # Create or update 'resetAttr'
            reset_attr = '{}.resetAttr'.format(obj)
            if mc.objExists(reset_attr):
                mc.setAttr(reset_attr, lock=False)
                mc.setAttr(reset_attr, rstAt_val, lock=True, type='string')
                LOGGER.debug('{}Reset value updated on: {}'.format(
                    ind.nt(5), obj))
            else:
                mc.addAttr(obj, ln='resetAttr', dt='string')
                mc.setAttr(
                    (obj + '.resetAttr'), rstAt_val,
                    lock=True, type='string')
                LOGGER.debug(
                    '{}Reset attribut created on: {}'
                    .format(ind.nt(5), obj))


def store_default_values(anim_controllers=[], indent=0):
    """Store DEfault Values."""
    ind = Indent(indent)
    # Check given anim_controllers' list
    if not check_anim_controllers_list(anim_controllers=anim_controllers):
        raise RuntimeError('No anim_controller was provided.')

    # Store Every Attribute's Default Value ###
    LOGGER.debug("{}Storing Every Attribute's Default Value...".format(
        ind.nt(1)))

    LOGGER.debug('{}anim_controllers: {}'.format(ind.nt(1), anim_controllers))
    add_resetAttribut(listObj=anim_controllers)
    LOGGER.debug("{}Done.".format(ind.nt(1)))


def get_stored_reset_attr_data(
        item, naming_convention=DEFAULT_NAMING_CONVENTION, indent=0):
    """
    :return: Stored Reset Attr Data.
    :rtype: dict
    """
    ind = Indent(indent)
    LOGGER.debug('Getting stored_reset_attr_data...')
    LOGGER.debug('{}item: {}'.format(ind.nt(1), item))
    reset_attr_name = naming.get_reset_attr_name(naming_convention)
    LOGGER.debug('{}reset_attr_name: {}'.format(ind.nt(1), reset_attr_name))
    result = {}
    full_name_attr = '{}.{}'.format(item, reset_attr_name)
    if not pm.objExists(full_name_attr):
        raise rig_exceptions.MissingResetAttributeError(
            'Item \'{}\' has no \'{}\' attribute'.format(
                item, reset_attr_name))
    reset_data_attr = pm.Attribute(full_name_attr)
    LOGGER.debug('{}reset_data_attr: {}'.format(ind.nt(1), reset_data_attr))
    result = ast.literal_eval(reset_data_attr.get())
    LOGGER.debug('{}result: {}'.format(ind.nt(1), result))
    return result


def get_single_attr_data(item, attr, type_exceptions=('string',), indent=0):
    ind = Indent(indent)
    LOGGER.debug('{}- attr: {}'.format(ind.nt(2), attr))

    full_attr_name = str(item) + '.' + attr
    LOGGER.debug('{}full_attr_name: {}'.format(ind.nt(3), full_attr_name))

    full_attr = pm.Attribute(full_attr_name)
    LOGGER.debug('{}full_attr: {}'.format(ind.nt(3), full_attr))

    attr_type = full_attr.get(type=True)
    LOGGER.debug('{}attr_type: {}'.format(ind.nt(3), attr_type))

    tolerance = 0.00001

    if attr_type not in PM_NON_RESETABLE_ATTRIBUTE_TYPES:
        LOGGER.debug('{}item: {} ({})'.format(ind.nt(4), item, type(item)))
        LOGGER.debug('{}full_attr: {} ({})'.format(
            ind.nt(4), full_attr, type(full_attr)))
        current_value = full_attr.get()

        user_defined = pm.listAttr(
            full_attr, m=False, v=True, k=True, shortNames=True, ud=True)
        if user_defined:
            LOGGER.debug('{}is user_defined.'.format(ind.nt(5)))

            if full_attr.type() in type_exceptions:
                LOGGER.debug(
                    'Attribute {} is of exception type: {} and will be '
                    'skipped.'.format(full_attr, full_attr.type()))
                raise TypeError(
                    'User Defined attribute {} is of type {} and will be '
                    'ignored.'.format(full_attr, full_attr.type()))
            default_value = pm.addAttr(full_attr, q=True, dv=True)
            LOGGER.debug('{}default_value: {}'.format(
                ind.nt(6), default_value))
            if default_value is None:
                raise ValueError(
                    'User Defined attribute\'s Default value is None.')

            low_default = default_value - tolerance
            high_default = default_value + tolerance
            if not low_default < current_value < high_default:
                LOGGER.debug(
                    '{}Updating default value ({}) with current value: {}'
                    '...'.format(ind.nt(7), default_value, current_value))
                pm.addAttr(full_attr, e=True, dv=current_value)
                default_value = pm.addAttr(full_attr, q=True, dv=True)
                LOGGER.debug('{}new default_value: {}'.format(
                    ind.nt(8), default_value))
            else:
                LOGGER.debug(
                    '{}default value ({}) is already the same as current '
                    'value: {}...'.format(
                        ind.nt(7), default_value, current_value))
        else:
            default_value = DV_TABLE.get(attr, None)
            LOGGER.debug('{}default_value: {}'.format(
                ind.nt(5), default_value))
            if default_value is None:
                raise ValueError(
                    'Unable to get a proper default_Value for attr {}'
                    .format(attr))

            low_default = default_value - tolerance
            high_default = default_value + tolerance
            if not low_default < current_value < high_default:
                LOGGER.debug(
                    '{}current_value ({}) is different from default_value'
                    ' ({})'.format(
                        ind.nt(6), current_value, default_value))
                value = full_attr.get()
                LOGGER.debug('value: {}'.format(value))
                return value
    raise RuntimeError('Unable to define reset_attr_data for {}'.format(
        full_attr))


def get_reset_attr_data(
        item, type_exceptions=('string',),
        naming_convention=DEFAULT_NAMING_CONVENTION, indent=0):
    """Get Reset Attribut Data.
    :param item: item to get reset_attr_data from
    :param naming_convention: naming convention (default Supamonks)
    :param indent: Defines the logging indent (default: 0)
    :return: Every default value that is not default (0, or 1 for scale)
    :rtype: dict
    """
    ind = Indent(indent)
    LOGGER.debug('{}Getting reset_attr_data...'.format(ind.nt()))
    LOGGER.debug('{}item: {}'.format(ind.nt(1), item))

    reset_attr_data = {}

    # get keyable attrs
    attrs = attributes.get_item_attrs(item, short_names=True)
    if not attrs:
        return reset_attr_data

    # get string store attribute
    reset_attr_name = naming.get_reset_attr_name(naming_convention)

    # remove reset_attr_name from attrs
    if reset_attr_name in attrs:
        attrs.remove(reset_attr_name)

    # Fill reset_attr dict
    LOGGER.debug('{}Getting reset attr values...'.format(ind.nt(1)))
    for attr in attrs:
        try:
            value = get_single_attr_data(
                item, attr, type_exceptions=type_exceptions)
            LOGGER.debug('value: {}'.format(value))
            reset_attr_data[attr] = value
        except Exception as e:
            LOGGER.debug(e)

    LOGGER.debug('{}reset_attr_data: {}'.format(ind.nt(), reset_attr_data))
    return reset_attr_data


def add_reset_data_attr(item, reset_attr_name):
    reset_data_attr = smks_core.utils.maya.attributes.add.add_attr(item, 'string', ln=reset_attr_name)
    reset_data_attr.set(lock=False)
    return reset_data_attr


def unlock_reset_data_attr(reset_data_attr):
    LOGGER.debug(
        "reset_data_attr '{}' is locked. Unlocking it to update it...".format(
            reset_data_attr))
    reset_data_attr.set(lock=True)


def relock_reset_data_attr(reset_data_attr):
    LOGGER.debug("Re-locking reset_data_attr '{}'...".format(
        reset_data_attr))
    reset_data_attr.set(lock=True)


def get_reset_data_attr(item, naming_convention=DEFAULT_NAMING_CONVENTION):
    reset_attr_name = naming.get_reset_attr_name(naming_convention)
    reset_data_attr_name = '{}.{}'.format(item.name(), reset_attr_name)
    if not mc.objExists(reset_data_attr_name):
        LOGGER.debug(
            "Item '{}' has no {} attribute yet. Creating it..."
            .format(item, reset_data_attr_name))
        reset_data_attr = add_reset_data_attr(item, reset_attr_name)
    else:
        reset_data_attr = pm.Attribute(reset_data_attr_name)
    LOGGER.debug('reset_data_attr: {}'.format(reset_data_attr))
    return reset_data_attr


def store_reset_attr_data(item, naming_convention=DEFAULT_NAMING_CONVENTION):
    """Store Reset Attribute Data."""
    LOGGER.debug('Setting reset_attr_data...')
    LOGGER.debug('item: {} ({})'.format(item, type(item)))
    if not pm.objExists(item):
        raise RuntimeError("item: {} doesn't exist.".format(str(item)))
    item = pymel_tools.get_pymel_item(item)

    try:
        # Get reset data dictionnary
        reset_attr_data = get_reset_attr_data(item)
    except Exception as e:
        LOGGER.warning(str(e))
        reset_attr_data = {}

    # Convert it as a string
    str_reset_attr_data = str(reset_attr_data)
    LOGGER.debug('str_reset_attr_data: {}'.format(str_reset_attr_data))

    reset_data_attr = get_reset_data_attr(
        item, naming_convention=naming_convention)

    locked = reset_data_attr.get(lock=True)
    if locked:
        unlock_reset_data_attr(reset_data_attr)

    reset_data_attr.set(str_reset_attr_data)
    if locked:
        relock_reset_data_attr(reset_data_attr)

    LOGGER.debug('reset_attr_data: {}'.format(reset_data_attr.get()))
    LOGGER.debug("Successfully stored reset data.")
    return True


def store_items_reset_attr_data(items):
    """
    :param items: list of maya items
    """
    warnings = []
    for item in items:
        try:
            store_reset_attr_data(item)
        except Exception as e:
            traceback.print_exc()
            warning = str(e)
            warnings.append(warning)

    if warnings:
        for warning in warnings:
            LOGGER.warning(warning)
        raise RuntimeError(
            'store_items_reset_attr_data on {} items, ended with {} warnings'
            ' (see script editor for more details).'.format(
                len(items), len(warnings)))
    return warnings


def apply_resetAttribut(listObj=[], indent=0):
    """Apply Reset Attribut."""
    ind = Indent(indent)
    if not listObj:
        listObj = mc.ls(sl=True)

    listZero = [
        'translateX', 'translateY', 'translateZ',
        'rotateX', 'rotateY', 'rotateZ'
    ]
    listOne = [
        'scaleX', 'scaleY', 'scaleZ', 'visibility'
    ]

    for anim in listObj:
        if mc.objExists(anim + '.resetAttr'):
            toto = mc.getAttr((anim + '.resetAttr'), asString=True)
            d_attr = eval(toto)

            for i, e in enumerate(d_attr.keys()):
                attr = [list(d_attr.keys())[i]]
                ctrl_attr = anim + '.' + ''.join(attr)
                value = d_attr[e]

                if mc.objExists(ctrl_attr):
                    lockVal = mc.getAttr(ctrl_attr, lock=True)
                    if not lockVal:
                        try:
                            mc.setAttr(ctrl_attr, value)
                        except Exception:
                            LOGGER.debug(
                                '{}Could not set attribut: {}'
                                .format(ind.nt(8), ctrl_attr)
                            )
        else:
            attrs = mc.listAttr(anim, u=True, k=True)
            for at in attrs:
                if 'jointOrient' not in at and 'rotateOrder' not in at:
                    animAt = anim + '.' + at
                    lockVal = mc.getAttr(animAt, lock=True)
                    listCo = mc.listConnections(animAt, d=0, s=1)
                    typeAt = mc.getAttr(animAt, type=True)

                    if typeAt in NON_RESETABLE_ATTRIBUTE_TYPES:
                        print((
                            "ignoring at '{}' because of type '{}'..."
                            .format(at, typeAt)))
                        pass
                    else:
                        if not listCo and not lockVal:
                            if at in listZero:
                                mc.setAttr(animAt, 0)
                            elif at in listOne:
                                mc.setAttr(animAt, 1)
                            else:
                                dv = mc.addAttr(
                                    animAt, q=True, dv=True
                                )
                                mc.setAttr(animAt, dv)


def get_xform_default_value(attr_name):
    scale_attrs = ('sx', 'sy', 'sz', 'scaleX', 'scaleY', 'scaleZ')
    reset_value = 1 if attr_name in scale_attrs else 0
    return reset_value


def get_reset_value(
        full_attr, reset_attr_data, is_user_defined,
        type_exceptions=('string',), indent=0):
    """
    Get reset value either from reset_attr_data, or from attribute type default
     values.
    """
    ind = Indent(indent)

    if not isinstance(is_user_defined, bool):
        raise ValueError(
            'Expected an is_user_defined argument of type bool, got: {}'
            .format(type(is_user_defined)))

    if full_attr.type() in type_exceptions:
        raise TypeError('Attribute {} is of exception type: {}.'.format(
            full_attr, full_attr.type()))
    else:
        LOGGER.debug('{}Getting reset value for {}...'.format(
            ind.nt(), full_attr))

        attr_name = full_attr.attrName()
        LOGGER.debug('{}attr_name: {}'.format(ind.nt(1), attr_name))

        if is_user_defined:
            LOGGER.debug(
                '{}Getting reset value from user_defined default_value...'
                .format(ind.nt(2)))
            reset_value = pm.addAttr(full_attr, q=True, dv=True)
        else:
            LOGGER.debug(
                '{}Getting reset value from reset_attr_data...'
                .format(ind.nt(2)))
            reset_value = reset_attr_data.get(attr_name, None)
            if reset_value is None:
                LOGGER.debug(
                    '{}No reset_value could be found from reset_attr_data for '
                    'attr: {}'.format(ind.nt(1), full_attr))

                if attr_name in XFORM_ATTRIBUTES:
                    LOGGER.debug(
                        '{}attr_name \'{}\' is in XFORM_ATTRIBUTES.'.format(
                            ind.nt(1), attr_name))
                    reset_value = get_xform_default_value(attr_name)
                else:
                    raise RuntimeError(
                        'Unable to define reset_value for attribute \'{}\' '
                        'type ({}).'.format(attr_name, full_attr.type()))

    LOGGER.debug('{}reset_value: {}'.format(ind.nt(1), reset_value))
    return reset_value


@decorators.undoable
def reset_item_attrs(
        item, attr_exceptions=[], type_exceptions=('string',), indent=0):
    """Reset given item's attributes."""
    ind = Indent(indent)

    # type_exceptions = ('string',)
    LOGGER.debug("item: '{}'".format(item))

    kwargs = {'short_names': True, 'unlocked': True}

    all_attrs = attributes.get_item_attrs(item, **kwargs)
    amount = len(all_attrs)
    LOGGER.debug("{}Found {} attrs".format(ind.nt(1), amount))

    kwargs['user_defined'] = True
    user_attrs = attributes.get_item_attrs(item, **kwargs)
    LOGGER.debug("{}Found {} user defined attrs".format(
        ind.nt(1), len(user_attrs)))

    try:
        reset_attr_data = get_stored_reset_attr_data(item)
    except rig_exceptions.MissingResetAttributeError as e:
        reset_attr_data = {}
        LOGGER.warning(e)

    if reset_attr_data:
        LOGGER.debug("{}Found {} reset_attr data".format(
            ind.nt(1), len(list(reset_attr_data.items()))))
    else:
        LOGGER.warning("{}Item has no reset_attr data".format(ind.nt(1)))

    # Adding exceptions for visibility
    for _ in ('v', 'visibility'):
        if _ not in attr_exceptions:
            attr_exceptions.append(_)

    LOGGER.debug('{}attr_exceptions:'.format(ind.nt(1)))
    for attr_exception in attr_exceptions:
        LOGGER.warning('{}- {}'.format(ind.nt(2), attr_exception))

    # List user attributes
    user_attributes = pm.listAttr(item, k=True, ud=True)
    LOGGER.debug('{}user_attributes:'.format(ind.nt()))
    for attr in user_attributes:
        LOGGER.debug('{}- {}'.format(ind.nt(1), attr))

    reset = []
    skipped = []
    for i, attr in enumerate(all_attrs):
        try:
            full_attr = pm.Attribute(str(item) + '.' + str(attr))
            LOGGER.debug('{}- {}'.format(ind.nt(2), full_attr))

            # Check if type is in type exceptions
            if full_attr.type() in type_exceptions:
                raise TypeError('{} is of a type_exception ({}).'.format(
                    attr, full_attr.type()))

            # check if attr is in attr_exceptions
            elif attr in attr_exceptions:
                raise AttributeError('{} is an attr_exception.'.format(attr))
            else:
                # get reset value
                reset_value = get_reset_value(
                    full_attr,
                    reset_attr_data,
                    is_user_defined=attr in user_attributes,
                    type_exceptions=type_exceptions)

                for flag in ('lock',):
                    LOGGER.debug('{}Getting info for flag {}...'.format(
                        ind.nt(3), flag))
                    info = pm.getAttr(full_attr, **{flag: True})
                    LOGGER.debug('{}info: {}...'.format(ind.nt(4), info))
                    if pm.getAttr(full_attr, **{flag: True}):
                        LOGGER.debug('{}flag: {} is True'.format(
                            ind.nt(3), flag))
                        LOGGER.debug('{}is locked and will be skipped.'.format(
                            ind.nt(3)))
                        raise RuntimeError('{} is locked.'.format(attr))

                LOGGER.debug('{}Looking for input connections...'.format(
                    ind.nt(3)))
                # connections = pm.listConnections(full_attr)
                connections = rig_connections.get_incoming_connections(
                    full_attr)
                if connections:
                    for source_plug, dest_plug in connections:
                        LOGGER.debug('{}- {} > {}'.format(
                            ind.nt(3), source_plug, dest_plug))
                        source_type = source_plug.node().type()
                        if source_type not in ANIM_CURVE_TYPES:
                            raise RuntimeError(
                                '{} is connected to a node of type {}. Only '
                                'Animation Curve connections are allowed.'
                                .format(attr, source_type))

            full_attr.set(reset_value)
            pm.setKeyframe(
                item, attribute=attr,
                t=[pm.currentTime(), pm.currentTime()])
            reset.append(attr)
        except Exception as e:
            LOGGER.warning("Skipping attr {} because: {}".format(attr, str(e)))
            skipped.append(attr)

    if reset:
        LOGGER.info('Successfully reset {}/{} attributes.'.format(
            len(reset), amount))

    if skipped:
        LOGGER.info('Skipped {}/{} attributes:'.format(len(skipped), amount))
        for skipped_attr in skipped:
            LOGGER.info('{}- {}'.format(ind.nt(1), skipped_attr))
    return True

    # mc.headsUpMessage(message)


def check_anim_controllers_list(anim_controllers=[], indent=0):
    """Check anim controllers list."""
    ind = Indent(indent)
    # Check given anim_controllers' list
    if not anim_controllers:
        LOGGER.debug(
            "{}Error: No anim controller was provided.".format(ind.nt(2)))
        return 0

    for anim_controller in anim_controllers:
        LOGGER.debug('{}{}'.format(ind.nt(2), anim_controller))

    return 1


@decorators.undoable
def reset_items_attrs(items, attr_exceptions=[]):
    """Reset given items' attributes."""
    if not items:
        return 0
    items_amount = len(items)
    LOGGER.info('Resetting {} item{}...'.format(
        items_amount, 's' * (1 > items_amount)))
    LOGGER.debug('attr_exceptions: {}'.format(attr_exceptions))
    amount = 0

    mc.progressWindow(
        title='Resetting Attributes...', isInterruptable=True,
        maxValue=items_amount)

    for i, item in enumerate(items):
        mc.progressWindow(
            edit=True, progress=i, status='Item: {}/{}'.format(
                i, items_amount))
        if reset_item_attrs(item, attr_exceptions=attr_exceptions):
            amount += 1
    message = '{}reset {}/{} item{}.'.format(
        'Successfully ' * (amount > 0), amount, items_amount, 's' * (
            items_amount > 1))
    mc.progressWindow(endProgress=1)
    LOGGER.info(message)
    mc.headsUpMessage(message, time=3)
    return amount


def restore_default_values(anim_controllers, indent=0):
    """Restore Default Values."""
    ind = Indent(indent)
    # Check given anim_controllers' list
    if not check_anim_controllers_list(anim_controllers=anim_controllers):
        raise RuntimeError('No anim_controller was provided.')

    # Store Every Attribute's Default Value ###
    LOGGER.debug(
        "{}Restoring Every Attribute's Default Value...".format(ind.nt(1)))

    LOGGER.debug('{}anim_controllers: {}'.format(ind.nt(1), anim_controllers))
    apply_resetAttribut(listObj=anim_controllers)
    LOGGER.debug("{}Done.".format(ind.nt(1)))
