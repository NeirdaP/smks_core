"""Reset Attributes."""
from smks_core.utils.python import logging_tools
import traceback
import maya.cmds as mc
import pymel.core as pm
import ast
from smks_core.utils.maya import attributes
from smks_core.utils.maya import decorators
from smks_core.utils.maya import lib as maya_lib
from smks_core.rigging import lib
from smks_core.rigging import naming


SPACE = ' ' * 4
DEFAULT_NAMING_CONVENTION = naming.DEFAULT_NAMING_CONVENTION
RESET_ATTR_NAME = naming.get_reset_attr_name()


def add_resetAttribut(listObj=[]):
    """
    Add Reset Attribut Feature.

    :param listObj: list of items to reset
    """
    if not listObj:
        listObj = mc.ls(sl=True)

    for obj in listObj:
        LOGGER.debug('{}Object: {}'.format(SPACE * 3, obj))

        # List all keyable attributs
        LOGGER.debug('{}List all keyable attributes...'.format(SPACE * 3))
        all_attr = mc.listAttr(obj, k=True, u=True, se=True)
        if all_attr:
            for attr in all_attr:
                LOGGER.debug('{}{}'.format(SPACE * 5, attr))

            # Remove attribut in use and vector attributs
            LOGGER.debug('{}Looking for attributes to ignore...'.format(
                SPACE * 4))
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
                            SPACE * 6, attribut, typeAt, connections_amount))
                    if input_connections:
                        LOGGER.debug(
                            '{}has input connections and will be ignored'
                            .format(SPACE * 7, attribut))
                    if typeAt in ignored_types:
                        LOGGER.debug(
                            '{}is a {} attribute and will be ignored'.format(
                                SPACE * 7, attribut, typeAt))

                    if input_connections or typeAt in ignored_types:
                        LOGGER.debug(
                            '{}Ignoring {}.'.format(SPACE * 7, attribut))
                    else:
                        LOGGER.debug(
                            '{}is a valid attribute.'
                            .format(SPACE * 7, attribut))
                        valid_attrs.append(attribut)
                except Exception:
                    traceback.print_exc()

            if not valid_attrs:
                LOGGER.debug(
                    '{}No valid attribute could be found on {}.'.format(
                        SPACE * 5, obj))
                return

            LOGGER.debug('{}List of valid attributes of {}...'.format(
                SPACE * 4, obj))
            for valid_attr in valid_attrs:
                LOGGER.debug('{}'.format(SPACE * 5, valid_attr))

            # Create dictionnary
            LOGGER.debug('{}Creating dictionnary...'.format(SPACE * 4))
            d_attr = {}
            for attr in valid_attrs:
                LOGGER.debug('{}attr: {}'.format(SPACE * 5, attr))

                full_attr_name = '{}.{}'.format(obj, attr)
                LOGGER.debug(
                    '{}full_attr_name: {}'
                    .format(SPACE * 5, full_attr_name))

                value_rst = round(mc.getAttr(full_attr_name), 4)
                d_attr[attr] = value_rst

            rstAt_val = str(d_attr)

            # Create or update 'resetAttr'
            reset_attr = '{}.resetAttr'.format(obj)
            if mc.objExists(reset_attr):
                mc.setAttr(reset_attr, lock=False)
                mc.setAttr(reset_attr, rstAt_val, lock=True, type='string')
                LOGGER.debug('{}Reset value updated on: {}'.format(
                    SPACE * 5, obj))
            else:
                mc.addAttr(obj, ln='resetAttr', dt='string')
                mc.setAttr(
                    (obj + '.resetAttr'), rstAt_val,
                    lock=True, type='string')
                LOGGER.debug(
                    '{}Reset attribut created on: {}'
                    .format(SPACE * 5, obj))


def store_default_values(anim_controllers=[]):
    """Store DEfault Values."""
    # Check given anim_controllers' list
    if not check_anim_controllers_list(anim_controllers=anim_controllers):
        raise RuntimeError('No anim_controller was provided.')

    # Store Every Attribute's Default Value ###
    LOGGER.debug("{}Storing Every Attribute's Default Value...".format(SPACE))

    LOGGER.debug('{}anim_controllers: {}'.format(SPACE, anim_controllers))
    add_resetAttribut(listObj=anim_controllers)
    LOGGER.debug("{}Done.".format(SPACE))


def get_stored_reset_attr_data(
        item, naming_convention=DEFAULT_NAMING_CONVENTION):
    """
    :return: Stored Reset Attr Data.
    :rtype: dict
    """
    LOGGER.info('Getting stored_reset_attr_data...')
    LOGGER.info('{}item: {}'.format(SPACE, item))
    reset_attr_name = naming.get_reset_attr_name(naming_convention)
    result = {}
    try:
        reset_data_attr = pm.Attribute('{}.{}'.format(item, reset_attr_name))
        result = ast.literal_eval(reset_data_attr.get())
    except Exception as e:
        LOGGER.warning(e)
    finally:
        return result


def get_reset_attr_data(item, naming_convention=DEFAULT_NAMING_CONVENTION):
    """Get Reset Attribut Data."""
    LOGGER.debug('Getting reset_attr_data...')
    reset_attr_data = {}
    attrs = attributes.get_item_attrs(item)
    if not attrs:
        return reset_attr_data
    reset_attr_name = naming.get_reset_attr_name(naming_convention)
    if reset_attr_name in attrs:
        attrs.remove(reset_attr_name)
    for attr in attrs:
        LOGGER.debug(attr)
        full_attr = pm.Attribute(str(item) + '.' + attr)
        LOGGER.debug('{}{}'.format(SPACE, full_attr.get(type=True)))
        if full_attr.get(type=True) not in \
                lib.PM_NON_RESETABLE_ATTRIBUTE_TYPES:
            LOGGER.debug('item: {} ({})'.format(item, type(item)))
            LOGGER.debug('full_attr: {} ({})'.format(
                full_attr, type(full_attr)))
            reset_attr_data[attr] = full_attr.get()
    return reset_attr_data


def store_reset_attr_data(item, naming_convention=DEFAULT_NAMING_CONVENTION):
    """Store Reset Attribute Data."""
    LOGGER.debug('Setting reset_attr_data...')
    LOGGER.debug('item: {} ({})'.format(item, type(item)))
    if not pm.objExists(item):
        raise RuntimeError("item: {} doesn't exist.".format(str(item)))
    # Get reset data dictionnary
    reset_attr_data = get_reset_attr_data(item)
    if not reset_attr_data:
        raise RuntimeError(
            "No reset_attr_data could be found for item: {}.".format(item))
    # Convert it as a string
    str_reset_attr_data = str(reset_attr_data)
    reset_attr_name = naming.get_reset_attr_name(naming_convention)
    reset_data_attr = str(item) + '.' + reset_attr_name
    if not mc.objExists(reset_data_attr):
        LOGGER.debug(
            "Item '{}' has no {} attribute yet. Creating it..."
            .format(item, reset_data_attr))
        reset_data_attr = attributes.add_attr(
            item, 'string', ln=reset_attr_name)
        reset_data_attr.set(lock=False)
    else:
        reset_data_attr = pm.Attribute(reset_data_attr)

    locked = reset_data_attr.get(lock=True)
    if locked:
        LOGGER.debug(
            "reset_data_attr '{}' is locked. Unlocking it to update it..."
            .format(reset_data_attr))
        reset_data_attr.set(lock=True)
    # Set reset_data_attr's value to str_reset_attr_data
    # mc.setAttr(reset_data_attr, str_reset_attr_data, type='string')
    reset_data_attr.set(str_reset_attr_data)

    if locked:
        LOGGER.debug("Re-locking reset_data_attr '{}'...".format(
            reset_data_attr))
        reset_data_attr.set(lock=True)
    LOGGER.debug("Successfully stored reset data.")
    return True


def apply_resetAttribut(listObj=[]):
    """Apply Reset Attribut."""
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
                attr = [d_attr.keys()[i]]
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
                                .format(SPACE * 8, ctrl_attr)
                            )
        else:
            attrs = mc.listAttr(anim, u=True, k=True)
            for at in attrs:
                if 'jointOrient' not in at and 'rotateOrder' not in at:
                    animAt = anim + '.' + at
                    lockVal = mc.getAttr(animAt, lock=True)
                    listCo = mc.listConnections(animAt, d=0, s=1)
                    typeAt = mc.getAttr(animAt, type=True)

                    if typeAt in lib.NON_RESETABLE_ATTRIBUTE_TYPES:
                        print(
                            "ignoring at '{}' because of type '{}'..."
                            .format(at, typeAt))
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


@decorators.undoable
def reset_item_attrs(item, exceptions=[], type_exceptions=('string',)):
    """Reset given item's attributes."""

    reset_amount = 0
    # type_exceptions = ('string',)
    LOGGER.debug("item: '{}'".format(item))
    keyable_attrs = pm.listAttr(item, k=True)
    custom_attributes = pm.listAttr(item, k=True, ud=True)
    amount = len(keyable_attrs)
    LOGGER.debug("{}Found {} keyable unlocked attrs".format(SPACE, amount))

    reset_attr_data = get_stored_reset_attr_data(item)
    if reset_attr_data:
        LOGGER.debug("{}Found {} reset_attr data".format(
            SPACE, len(reset_attr_data.items())))
    LOGGER.debug("{}Item has no reset_attr data".format(SPACE))

    # Adding exception for visibility
    if 'visibility' not in exceptions:
        exceptions.append('visibility')

    for i, attr in enumerate(keyable_attrs):
        full_attr = pm.Attribute(str(item) + '.' + str(attr))
        LOGGER.debug('{}- {}'.format(SPACE * 2, full_attr))
        LOGGER.debug('{}Getting reset value...'.format(SPACE * 3))
        reset_value = reset_attr_data.get(attr, None)
        if reset_value is None:
            LOGGER.debug(
                '{}No reset_value could be found for attr: {}'.format(
                    SPACE * 4, attr))
            reset_value = 1 if 'scale' in attr else 0
            if attr in custom_attributes and \
                    full_attr.type() not in type_exceptions:
                reset_value = pm.addAttr(full_attr, q=True, dv=True)
            LOGGER.debug('{}Using {} as reset_value'.format(
                SPACE * 4, reset_value))

        skip = False
        if attr in exceptions:
            LOGGER.debug(
                '{}is in the exceptions list and will be skipped.'.format(
                    SPACE * 3))
            skip = True

        for flag in ('lock',):
            LOGGER.debug('{}Getting info for flag {}...'.format(
                SPACE * 3, flag))
            info = pm.getAttr(full_attr, **{flag: True})
            LOGGER.debug('{}info: {}...'.format(SPACE * 4, info))
            if pm.getAttr(full_attr, **{flag: True}):
                LOGGER.debug('{}flag: {} is True'.format(SPACE * 3, flag))
                LOGGER.debug('{}is locked and will be skipped.'.format(
                    SPACE * 3))
                skip = True

        LOGGER.debug('{}Looking for input connections...'.format(SPACE * 3))
        connections = pm.listConnections(full_attr)
        if connections:
            for connection in connections:
                if connection.type() not in maya_lib.ANIM_CURVE_TYPES:
                    LOGGER.debug(
                        '{}is connected with type {} and will be skipped.'
                        .format(SPACE * 3, connection.type()))
                    skip = True

        if full_attr.type() in type_exceptions:
            LOGGER.debug(
                '{}is of a type exception and will be skipped.'.format(
                    SPACE * 3))
            skip = True

        if not skip:
            LOGGER.debug("{}Resetting attr '{}' to value: {}".format(
                SPACE * 3, attr, reset_value))
            try:
                full_attr.set(reset_value)
                pm.setKeyframe(
                    item, attribute=attr,
                    t=[pm.currentTime(), pm.currentTime()])
            except Exception as e:
                LOGGER.warning(e)
            finally:
                reset_amount += 1
        else:
            LOGGER.debug("{}Skipping attr...".format(SPACE * 3, attr))
    return True
    message = 'reset {}/{} attributes.'.format(reset_amount, amount)
    if amount:
        message = ' '.join(['Successfully', message])
    LOGGER.info(message)
    mc.headsUpMessage(message)


def check_anim_controllers_list(anim_controllers=[]):
    """Check anim controllers list."""
    # Check given anim_controllers' list
    if not anim_controllers:
        LOGGER.debug(
            "{}Error: No anim controller was provided.".format(SPACE * 2))
        return 0

    for anim_controller in anim_controllers:
        LOGGER.debug('{}{}'.format(SPACE * 2, anim_controller))

    return 1


@decorators.undoable
def reset_items_attrs(items, exceptions=[]):
    """Reset given items' attributes."""
    items_amount = len(items)
    LOGGER.info('Resetting {} item{}...'.format(
        items_amount, 's' * (1 > items_amount)))
    LOGGER.info('exceptions: {}'.format(exceptions))
    amount = 0

    mc.progressWindow(
        title='Resetting Attributes...', isInterruptable=True,
        maxValue=items_amount)

    for i, item in enumerate(items):
        mc.progressWindow(
            edit=True, progress=i, status='Item: {}/{}'.format(
                i, items_amount))
        if reset_item_attrs(item, exceptions=exceptions):
            amount += 1
    message = '{}reset {}/{} item{}.'.format(
        'Successfully ' * (amount > 0), amount, items_amount, 's' * (
            items_amount > 1))
    mc.progressWindow(endProgress=1)
    LOGGER.info(message)
    mc.headsUpMessage(message, time=3)
    return amount


def restore_default_values(anim_controllers):
    """Restore Default Values."""
    # Check given anim_controllers' list
    if not check_anim_controllers_list(anim_controllers=anim_controllers):
        raise RuntimeError('No anim_controller was provided.')

    # Store Every Attribute's Default Value ###
    LOGGER.debug(
        "{}Restoring Every Attribute's Default Value...".format(SPACE))

    LOGGER.debug('{}anim_controllers: {}'.format(SPACE, anim_controllers))
    apply_resetAttribut(listObj=anim_controllers)
    LOGGER.debug("{}Done.".format(SPACE * 1))
