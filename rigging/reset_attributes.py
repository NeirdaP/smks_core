"""Reset Attributes."""
import logging
import traceback
import maya.cmds as mc
import pymel.core as pm
import ast
from . import lib
from smks_core.utils.maya import attributes, decorators, lib as maya_lib
from . import naming


SPACE = ' ' * 4
DEFAULT_NAMING_CONVENTION = naming.DEFAULT_NAMING_CONVENTION
RESET_ATTR_NAME = naming.get_reset_attr_name()


def add_resetAttribut(listObj=[]):
    """Add Reset Attribut Feature."""
    if not listObj:
        listObj = mc.ls(sl=True)

    for obj in listObj:
        logging.debug('{}Object: {}'.format(SPACE * 3, obj))

        # List all keyable attributs
        logging.debug('{}List all keyable attributes...'.format(SPACE * 3))
        all_attr = mc.listAttr(obj, k=True, u=True, se=True)
        if all_attr:
            for attr in all_attr:
                logging.debug('{}{}'.format(SPACE * 5, attr))

            # Remove attribut in use and vector attributs
            logging.debug(
                '{}Looking for attributes to ignore...'.format(SPACE * 4))
            valid_attrs = []
            ignored_types = ['double3', 'string', 'float3']
            for attribut in all_attr:
                try:
                    # get attribut's input connections
                    input_connections = mc.listConnections(
                        (obj + '.' + attribut),
                        d=False,
                        s=True
                    )
                    connections_amount = 0
                    if input_connections:
                        connections_amount = len(input_connections)
                    # get attribute's type
                    typeAt = mc.getAttr(
                        (obj + '.' + attribut),
                        type=True
                    )

                    logging.debug(
                        '{}Attribute: {} (type: {}) (connections: {})'
                        .format(
                            SPACE * 6, attribut, typeAt,
                            connections_amount)
                    )
                    if input_connections:
                        logging.debug(
                            '{}has input connections and will be ignored'
                            .format(SPACE * 7, attribut)
                        )
                    if typeAt in ignored_types:
                        logging.debug(
                            '{}is a {} attribute and will be ignored'
                            .format(SPACE * 7, attribut, typeAt)
                        )

                    if input_connections or typeAt in ignored_types:
                        logging.debug(
                            '{}Ignoring {}.'.format(SPACE * 7, attribut)
                        )
                    else:
                        logging.debug(
                            '{}is a valid attribute.'
                            .format(SPACE * 7, attribut)
                        )
                        valid_attrs.append(attribut)
                except Exception:
                    traceback.print_exc()

            if not valid_attrs:
                logging.debug(
                    '{}No valid attribute could be found on {}.'
                    .format(SPACE * 5, obj)
                )
                return

            logging.debug(
                '{}List of valid attributes of {}...'
                .format(SPACE * 4, obj)
            )
            for valid_attr in valid_attrs:
                logging.debug('{}'.format(SPACE * 5, valid_attr))

            # Create dictionnary
            logging.debug('{}Creating dictionnary...'.format(SPACE * 4))
            d_attr = {}
            for attr in valid_attrs:
                logging.debug('{}attr: {}'.format(SPACE * 5, attr))

                full_attr_name = '{}.{}'.format(obj, attr)
                logging.debug(
                    '{}full_attr_name: {}'
                    .format(SPACE * 5, full_attr_name))

                value_rst = round(mc.getAttr(full_attr_name), 4)
                d_attr[attr] = value_rst

            rstAt_val = str(d_attr)

            # Create or update 'resetAttr'
            if mc.objExists(obj + '.resetAttr'):
                mc.setAttr((obj + '.resetAttr'), lock=False)
                mc.setAttr(
                    (obj + '.resetAttr'),
                    rstAt_val, lock=True, type='string'
                )
                logging.debug(
                    '{}Reset value updated on: {}'.format(SPACE * 5, obj)
                )
            else:
                mc.addAttr(obj, ln='resetAttr', dt='string')
                mc.setAttr(
                    (obj + '.resetAttr'), rstAt_val,
                    lock=True, type='string'
                )
                logging.debug(
                    '{}Reset attribut created on: {}'
                    .format(SPACE * 5, obj)
                )


def store_default_values(anim_controllers=[]):
    """Store DEfault Values."""
    # Check given anim_controllers' list
    if not check_anim_controllers_list(anim_controllers=anim_controllers):
        raise RuntimeError('No anim_controller was provided.')

    # Store Every Attribute's Default Value ###
    logging.debug("{}Storing Every Attribute's Default Value...".format(SPACE))

    logging.debug('{}anim_controllers: {}'.format(SPACE, anim_controllers))
    add_resetAttribut(listObj=anim_controllers)
    logging.debug("{}Done.".format(SPACE))


def get_stored_reset_attr_data(
        item, naming_convention=DEFAULT_NAMING_CONVENTION):
    """
    :return: Stored Reset Attr Data.
    :rtype: dict
    """
    logging.info('Getting stored_reset_attr_data...')
    logging.info('{}item: {}'.format(SPACE, item))
    reset_attr_name = naming.get_reset_attr_name(naming_convention)
    result = {}
    try:
        reset_data_attr = pm.Attribute('{}.{}'.format(item, reset_attr_name))
        result = ast.literal_eval(reset_data_attr.get())
    except Exception as e:
        logging.warning(e)
    finally:
        return result


def get_reset_attr_data(item, naming_convention=DEFAULT_NAMING_CONVENTION):
    """Get Reset Attribut Data."""
    logging.debug('Getting reset_attr_data...')
    reset_attr_data = {}
    attrs = attributes.get_item_attrs(item)
    if not attrs:
        return reset_attr_data
    reset_attr_name = naming.get_reset_attr_name(naming_convention)
    if reset_attr_name in attrs:
        attrs.remove(reset_attr_name)
    for attr in attrs:
        logging.debug(attr)
        full_attr = pm.Attribute(str(item) + '.' + attr)
        logging.debug('{}{}'.format(SPACE, full_attr.get(type=True)))
        if full_attr.get(type=True) not in \
                lib.PM_NON_RESETABLE_ATTRIBUTE_TYPES:
            logging.debug('item: {} ({})'.format(item, type(item)))
            logging.debug('full_attr: {} ({})'.format(
                full_attr, type(full_attr)))
            reset_attr_data[attr] = full_attr.get()
    return reset_attr_data


def store_reset_attr_data(item, naming_convention=DEFAULT_NAMING_CONVENTION):
    """Store Reset Attribute Data."""
    logging.debug('Setting reset_attr_data...')
    logging.debug('item: {} ({})'.format(item, type(item)))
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
        logging.debug(
            "Item '{}' has no {} attribute yet. Creating it..."
            .format(item, reset_data_attr))
        reset_data_attr = attributes.add_attr(
            item, 'string', ln=reset_attr_name)
        reset_data_attr.set(lock=False)
    else:
        reset_data_attr = pm.Attribute(reset_data_attr)

    locked = reset_data_attr.get(lock=True)
    if locked:
        logging.debug(
            "reset_data_attr '{}' is locked. Unlocking it to update it..."
            .format(reset_data_attr))
        reset_data_attr.set(lock=True)
    # Set reset_data_attr's value to str_reset_attr_data
    # mc.setAttr(reset_data_attr, str_reset_attr_data, type='string')
    reset_data_attr.set(str_reset_attr_data)

    if locked:
        logging.debug("Re-locking reset_data_attr '{}'...".format(
            reset_data_attr))
        reset_data_attr.set(lock=True)
    logging.debug("Successfully stored reset data.")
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
                            logging.debug(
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

# def apply_reset_attr_data(item, attr_filter=(False, False, False)):
#     """Apply Reset Attr Data."""
#     logging.debug('item: {}'.format(item))

#     # Filtering
#     attrs_long_name = []
#     attrs_short_name = []
#     if attr_filter:
#         translates, rotates, scales = attr_filter
#         if translates:
#             logging.debug('Reset translates is: ON')
#             attrs_long_name.append('translate')
#             attrs_short_name.append('t')
#         if rotates:
#             logging.debug('Reset rotates is: ON')
#             attrs_long_name.append('rotate')
#             attrs_short_name.append('r')
#         if scales:
#             logging.debug('Reset scales is: ON')
#             attrs_long_name.append('scale')
#             attrs_short_name.append('s')
#     logging.debug('attrs_long_name: {}...'.format(attrs_long_name))
#     logging.debug('attrs_short_name: {}...'.format(attrs_short_name))

#     filtered_attrs = []
#     for long_name_attr, short_name_attr in \
#             zip(attrs_long_name, attrs_short_name):
#         for axis in ('x', 'y', 'z'):
#             filtered_attrs.append('{}{}'.format(short_name_attr, axis))
#             filtered_attrs.append(
#                 '{}{}'.format(long_name_attr, axis.capitalize()))
#     logging.debug('filtered_attrs: {}...'.format(filtered_attrs))

#     reset_attr_data = get_stored_reset_attr_data(item)
#     if reset_attr_data:
#         for attr, value in reset_attr_data.iteritems():
#             logging.debug('attr: {}...'.format(attr))
#             locked = mc.getAttr('.'.join([item, attr]), lock=True)
#             if not locked:
#                 if filtered_attrs:
#                     if attr in filtered_attrs:
#                         logging.debug('Attr is in filtered_attrs...')
#                         logging.debug(
#                             'Setting value {} on attr {}...'
#                             .format(attr, value))
#                         mc.setAttr('.'.join([item, attr]), value)
#                 else:
#                     logging.debug(
#                         'Setting value {} on attr {}...'.format(attr, value))
#                     mc.setAttr('.'.join([item, attr]), value)


@decorators.undoable
def reset_item_attrs(item, exceptions=[], type_exceptions=('string',)):
    """Reset given item's attributes."""

    reset_amount = 0
    # type_exceptions = ('string',)
    logging.debug("item: '{}'".format(item))
    keyable_attrs = pm.listAttr(item, k=True)
    custom_attributes = pm.listAttr(item, k=True, ud=True)
    amount = len(keyable_attrs)
    logging.debug("{}Found {} keyable unlocked attrs".format(SPACE, amount))
    # mc.progressWindow(
    #     title='Resetting Attributes...',
    #     progress=0,
    #     status='Vertex {}/{}'.format(0, amount),
    #     isInterruptable=True,
    #     maxValue=amount)

    reset_attr_data = get_stored_reset_attr_data(item)
    if reset_attr_data:
        logging.debug("{}Found {} reset_attr data".format(
            SPACE, len(reset_attr_data.items())))
    logging.debug("{}Item has no reset_attr data".format(SPACE))

    # Adding exception for visibility
    if 'visibility' not in exceptions:
        exceptions.append('visibility')

    for i, attr in enumerate(keyable_attrs):
        # if mc.progressWindow(query=True, isCancelled=True):
        #     raise RuntimeError('Cancelled')

        # mc.progressWindow(
        #     edit=True, progress=i, status='Vertex: {}/{}'.format(i, amount))
        full_attr = pm.Attribute(str(item) + '.' + str(attr))
        logging.debug('{}- {}'.format(SPACE * 2, full_attr))
        logging.debug('{}Getting reset value...'.format(SPACE * 3))
        reset_value = reset_attr_data.get(attr, None)
        if reset_value is None:
            logging.debug(
                '{}No reset_value could be found for attr: {}'.format(
                    SPACE * 4, attr))
            reset_value = 1 if 'scale' in attr else 0
            if attr in custom_attributes and \
                    full_attr.type() not in type_exceptions:
                reset_value = pm.addAttr(full_attr, q=True, dv=True)
            logging.debug('{}Using {} as reset_value'.format(
                SPACE * 4, reset_value))

        skip = False
        if attr in exceptions:
            logging.debug(
                '{}is in the exceptions list and will be skipped.'.format(
                    SPACE * 3))
            skip = True

        for flag in ('lock',):
            logging.debug('{}Getting info for flag {}...'.format(
                SPACE * 3, flag))
            info = pm.getAttr(full_attr, **{flag: True})
            logging.debug('{}info: {}...'.format(SPACE * 4, info))
            if pm.getAttr(full_attr, **{flag: True}):
                logging.debug('{}flag: {} is True'.format(SPACE * 3, flag))
                logging.debug('{}is locked and will be skipped.'.format(
                    SPACE * 3))
                skip = True

        logging.debug('{}Looking for input connections...'.format(SPACE * 3))
        connections = pm.listConnections(full_attr)
        if connections:
            for connection in connections:
                if connection.type() not in maya_lib.ANIM_CURVE_TYPES:
                    logging.debug(
                        '{}is connected with type {} and will be skipped.'
                        .format(SPACE * 3, connection.type()))
                    skip = True

        if full_attr.type() in type_exceptions:
            logging.debug(
                '{}is of a type exception and will be skipped.'.format(
                    SPACE * 3))
            skip = True

        if not skip:
            logging.debug("{}Resetting attr '{}' to value: {}".format(
                SPACE * 3, attr, reset_value))
            try:
                full_attr.set(reset_value)
                pm.setKeyframe(
                    item, attribute=attr,
                    t=[pm.currentTime(), pm.currentTime()])
            except Exception as e:
                logging.warning(e)
            finally:
                reset_amount += 1
        else:
            logging.debug("{}Skipping attr...".format(SPACE * 3, attr))
    return True
    message = 'reset {}/{} attributes.'.format(reset_amount, amount)
    if amount:
        message = ' '.join(['Successfully', message])
    # mc.progressWindow(endProgress=1)
    logging.info(message)
    mc.headsUpMessage(message)


@decorators.undoable
def reset_items_attrs(items, exceptions=[]):
    """Reset given items' attributes."""
    items_amount = len(items)
    logging.info('Resetting {} item{}...'.format(
        items_amount, 's' * (1 > items_amount)))
    logging.info('exceptions: {}'.format(exceptions))
    amount = 0
    # mc.progressWindow(
    #     title='Resetting Attributes...',
    #     progress=amount,
    #     status='Item {}/{}'.format(amount, items_amount),
    #     isInterruptable=True,
    #     maxValue=items_amount)

    mc.progressWindow(
        title='Resetting Attributes...', isInterruptable=True,
        maxValue=items_amount)

    for i, item in enumerate(items):
        # if mc.progressWindow(query=True, isCancelled=True):
        #     raise RuntimeError('Cancelled')

        mc.progressWindow(
            edit=True, progress=i,
            status='Item: {}/{}'.format(i, items_amount))
        if reset_item_attrs(item, exceptions=exceptions):
            amount += 1
    message = 'reset {}/{} item{}.'.format(
        amount, items_amount, 's' * (items_amount > 1))
    if amount:
        message = ' '.join(['Successfully', message])
    mc.progressWindow(endProgress=1)
    logging.info(message)
    mc.headsUpMessage(message, time=3)
    return amount
