"""Attributes Module."""
import logging
import maya.cmds as mc
import pymel.core as pm
import pprint
import traceback
import random
from . import lib
from smks_core.utils.python import list_tools
from smks_core.utils.maya import decorators


SPACE = ' ' * 4


def get_s(input_list):
    if type(input_list) not in (list, tuple):
        raise TypeError(
            'input_list should either be of type {} or {}, got {}'.format(
                list, tuple, type(input_list)))
    return 's' * len(input_list)


def get_multi_smart_dv(dv):
    smart_dvs = []
    if type(dv) in (list, tuple):
        if len(dv) not in (1, 3):
            raise RuntimeError(
                'Length of default values list should be either 1 or 3. Got {}'
                .format(len(dv)))
        for value in dv:
            smart_dvs.append(value)
    elif type(dv) is float:
        smart_dvs = [dv] * 3
    return smart_dvs


def format_dv(attr_type, dv):
    """
    Return given dv value of the appropriate python type based on given maya
    attr_type and pymel mapped types.
    """
    logging.debug('Formating dv "{}" of type "{}"...'.format(dv, type(dv)))
    mapped_types = {
        'double': float,
        'long': int,
        'string': str,
        'bool': bool,
        # 'double3': Vector,
        # 'matrix': Matrix,
        'stringArray': [str],
        'enum': int,
    }
    if attr_type not in mapped_types:
        raise RuntimeError("attr_type '{}' is not in mapped_types {}".format(
            attr_type, mapped_types.keys()))
    python_type = mapped_types.get(attr_type)
    return python_type if python_type is None else python_type(dv)


def get_attr_names(item, attrs_args):
    """
    Given a list of attr_args (Maya Args), adds attributes to given item
    """
    attr_names = []
    for args in attrs_args:
        logging.debug("{}mc.addAttr('{}', **{})".format(SPACE * 2, item, args))
        mc.addAttr(str(item), **args)
        attr_name = '{}.{}'.format(item, args.get('ln'))
        logging.debug('{}Added attr: {} ({})'.format(
            SPACE * 2, attr_name, mc.objExists(attr_name)))

        # # Test if new attr exists
        # if not pm.objExists(attr_name):
        #     raise RuntimeError('Attribute {} was not created.'.format(
        #         attr_name))
        # if not pm.ls(attr_name):
        #     raise RuntimeError('Attribute {} was not created.'.format(
        #         attr_name))

        # # Get of which type should be the mewly created attr
        # if 'dt' in args:
        #     smart_type = args.get('dt', None)
        #     new_attr_type = pm.addAttr(attr_name, q=True, dt=True)
        # elif 'at' in args:
        #     smart_type = args.get('at', None)
        #     new_attr_type = pm.addAttr(attr_name, q=True, at=True)
        # else:
        #     raise TypeError(
        #         'Expected either DataType (dt) or AttributeType (at), got '
        #         'neither.')

        # logging.info('Checking if attr has been created...')
        # logging.info('pm.objExists({}): {}'.format(
        #     SPACE * 3, attr_name, pm.objExists(attr_name)))

        # if new_attr_type != smart_type:
        #     raise RuntimeError(
        #         'Created attr {} type ({}) is different from required type {}.'
        #         .format(attr_name, new_attr_type, smart_type))
        attr_names.append(attr_name)

    for _ in attr_names:
        logging.debug('{}- {}'.format(SPACE, _))
    return attr_names


# @decorators.undoable
def add_attr(
        item, attr_type, ln, nn=None, dt=None, at=None, en=None,
        min_value=None, max_value=None, dv=None, parent=None, children=[]):
    """Add Attr."""
    logging.debug('item: {}'.format(item))
    logging.debug('attr_type: {}'.format(attr_type))
    logging.debug('ln: {}'.format(ln))
    logging.debug('nn: {}'.format(nn))
    logging.debug('dt: {}'.format(dt))
    logging.debug('at: {}'.format(at))
    logging.info('en: {}'.format(en))
    logging.debug('min_value: {}'.format(min_value))
    logging.debug('max_value: {}'.format(max_value))
    logging.debug('dv: {}'.format(dv))
    logging.debug('parent: {}'.format(parent))
    logging.debug('children: {}'.format(children))

    if pm.objExists('{}.{}'.format(item, ln)):
        raise RuntimeError('An attribute nammed {}.{} already exists'.format(
            item, ln))

    if not ln:
        raise NameError('Please specify an attribute long name.')

    if '.' in ln:
        raise NameError(
            "Attribute long name '{}' contains forbidden character '.'"
            .format(ln))

    smart_types = [attr_type]
    smart_lns = [ln.split('|')[-1]]
    smart_nns = [nn] if nn else []
    smart_dvs = []

    # Multi Attributes --------------------------------------------------------
    if attr_type in lib.MULTI_ATTRIBUTE_TYPES:
        # attr_type needs to change for children
        simple_type = 'double'
        if simple_type in attr_type:
            for i in range(3):
                smart_types.append(simple_type)

        # ln needs to change for children -------------------------------------
        if not children:
            for axis in lib.AXES:
                smart_lns.append('{}{}'.format(ln, axis))
                if nn:
                    smart_nns.append('{}{}'.format(nn, axis))
        else:
            for child in children:
                smart_lns.append('{}{}'.format(ln, child))
                if nn:
                    smart_nns.append('{}{}'.format(nn, child))

        if len(smart_lns) != len(smart_types):
            raise RuntimeError(
                'Amounts of longs names ({}) and types ({}) do not match!'
                .format(len(smart_lns), len(smart_types)))

        smart_dvs = get_multi_smart_dv(dv) if dv else []
    else:
        if dv is not None:
            smart_dvs.append(format_dv(attr_type, dv))

    # Print smart_dvs ---------------------------------------------------------
    logging.debug('smart_dvs:')
    for dv in smart_dvs:
        logging.debug("{}- '{}' ({})".format(SPACE, dv, type(dv)))

    # Define new attributes arguments list ------------------------------------
    attrs_args = []
    smart_parent = parent
    n = 0
    lock = False
    for smart_type, smart_ln in zip(smart_types, smart_lns):
        # logging.info('{}smart_type: {}'.format(SPACE, smart_type))
        args = {
            'ln': smart_ln,
            'keyable': True,
        }

        if smart_nns:
            args['nn'] = smart_nns[n]

        if smart_type in (
                'bool', 'long', 'float', 'enum', 'double',
                'double3', 'float3'
        ):
            args['at'] = smart_type
            if smart_parent:
                args['p'] = smart_parent

            if min_value is not None:
                args['min'] = min_value
            if max_value is not None:
                args['max'] = max_value
            if dv is not None:
                args['dv'] = dv

            if smart_type in lib.MULTI_ATTRIBUTE_TYPES:
                smart_parent = smart_ln
            else:
                if smart_dvs:
                    args['dv'] = smart_dvs[n]
                if smart_type == 'enum':
                    args['en'] = en
                    args['minValue'] = 0
                    args['maxValue'] = len(en.split(':'))
                    args['hasMinValue'] = False
                    args['hasMaxValue'] = False

        elif smart_type in ('string', ):
            args['dt'] = smart_type
        elif smart_type == 'separator':
            args['at'] = 'enum'
            args['en'] = ' '
            args['nn'] = '[{}]{}'.format(
                ' '.join([_.capitalize() for _ in ln.split('_')]), ' ' * 10)
            lock = True
        else:
            raise RuntimeError("Unrecognized smart_type '{}'.".format(
                smart_type))

        # Print args ----------------------------------------------------------
        for key, value in args.iteritems():
            logging.debug('{}{}: {}'.format(SPACE, key, value))

        attrs_args.append(args)
        n += 1

    # Create all Attributes in a row (because of maya API) and list them all --
    logging.debug('Creating {} attribute{}...'.format(
        len(attrs_args), 's' * (len(attrs_args) > 1)))
    logging.debug('{}attrs_args:'.format(SPACE))
    # pprint.pprint(attrs_args)
    # for attr_args in attrs_args:
    #     for key, value in attr_args:
    #         logging.info('{}- {}: {}'.format(SPACE * 3, key, value))

    attr_names = get_attr_names(item, attrs_args)

    # Check attributes and set default value and lock state -------------------
    new_attrs = []
    for attr_name in attr_names:
        logging.debug('pm.objExists({}): {}'.format(
            attr_name, pm.objExists(attr_name)))
        new_attr = pm.Attribute(attr_name)
        logging.debug('new_attr: {}'.format(new_attr))
        new_attrs.append(new_attr)

    for new_attr in new_attrs:
        if not pm.objExists(new_attr):
            raise RuntimeError('Could not create attribute {}'.format(
                new_attr))

        # Default Value and Lock ----------------------------------------------
        kwargs = {'lock': lock}
        if smart_dvs:
            logging.debug('{}Setting {} default value{}...'.format(
                SPACE, len(smart_dvs), 's' * len(smart_dvs)))
            for smart_dv in smart_dvs:
                logging.debug('{}- {}'.format(SPACE * 2, smart_dv))
                if smart_type in ('string', ):
                    logging.debug('{}(type {})'.format(SPACE * 3, smart_type))
                    kwargs['type'] = smart_type
                else:
                    logging.debug('{}(non-string types))'.format(SPACE * 3))

                minValue = pm.addAttr(new_attr, q=True, minValue=True)
                logging.debug('minValue: {}'.format(minValue))

                maxValue = pm.addAttr(new_attr, q=True, maxValue=True)
                logging.debug('maxValue: {}'.format(maxValue))

                logging.debug('minValue: {}'.format(pm.addAttr(
                    new_attr, q=True, minValue=True)))
                logging.debug('maxValue: {}'.format(pm.addAttr(
                    new_attr, q=True, maxValue=True)))

                hasMin = pm.addAttr(new_attr, q=True, hasMinValue=True)
                logging.debug('hasMinValue: {}'.format(hasMin))

                hasMax = pm.addAttr(new_attr, q=True, hasMaxValue=True)
                logging.debug('hasMaxValue: {}'.format(hasMax))

                if hasMin and hasMax:
                    if minValue > maxValue:
                        raise ValueError(
                            'minValue {} is greater than maxValue {}'.format(
                                minValue, maxValue))

                new_attr.set(smart_dv, **kwargs)

    if not new_attrs:
        raise RuntimeError('No attribute was created.')
    new_attr = new_attrs[0]

    # new_attr_type = pm.addAttr(new_attr, q=True, dt=True)
    # if new_attr_type != attr_type and attr_type != 'separator':
    #     raise RuntimeError(
    #         'Created attr {} type ({}) is different from required type {}.'
    #         .format(new_attr, new_attr_type, attr_type))

    logging.debug('Succesfully Added {} attribute{}:'.format(
        len(new_attrs), 's' * len(new_attrs)))
    logging.debug('{}- {}'.format(SPACE, new_attr))
    return new_attr


def add_separator(item, name):
    """Add a Separator Attribute to given item."""
    return add_attr(item, attr_type='separator', ln=name)


def get_item_attrs(item, ignore_parents_for_multi=False):
    """
    Get Item Attrs.

    Returns a list of given item's attributes
    Note: if optionnal 'ignore_parents_for_multi' argument is set to True,
    the returned list will never contain the multi attributes parent name
    (only it's children).
    """
    logging.debug("item: {}".format(item))

    if pm.objExists(item) == 0:
        raise NameError("given item '{}' doesn't exist".format(item))
    # raw_item_attrs = pm.listAttr(item, ud=True, m=False, v=True)
    raw_item_attrs = pm.listAttr(item, m=False, v=True, k=True)
    if not raw_item_attrs:
        return []
    item_attrs = []
    if ignore_parents_for_multi:
        for raw_item_attr in raw_item_attrs:
            full_name = '.'.join([item, raw_item_attr])
            parent_attr = pm.addAttr(full_name, q=True, parent=True)
            if raw_item_attr != parent_attr:
                item_attrs.append(raw_item_attr)
    else:
        item_attrs = list(raw_item_attrs)

    if item_attrs:
        logging.debug("item_attrs ({}):".format(len(item_attrs)))
        for item_attr in item_attrs:
            logging.debug(item_attr)

    return item_attrs


def copy_attributes(source_item, destination_item, copy_value=False):
    """
    Copy attributes.

    From source_item to destination_item
    (and copies the value as well if argument is provided as 'True')
    """
    if pm.objExists(source_item) == 0:
        raise NameError(
            "source_item '{}' doesn't exist.".format(source_item)
        )

    if pm.objExists(destination_item) == 0:
        return
        raise NameError(
            "destination_item '{}' doesn't exist.".format(destination_item)
        )

    # source_attrs = pm.listAttr(source_item, ud=True, m=False)
    source_attrs = get_item_attrs(source_item)
    if not source_attrs:
        msg = 'No source_attrs found from source_item {}.'.format(source_item)
        logging.error(msg)
        raise RuntimeError(msg)

    # output = None
    for source_attr in source_attrs:
        logging.debug("")
        logging.debug("source_attr: {}".format(source_attr))

        source_attr_full = '.'.join([source_item, source_attr])
        # Attr Type
        logging.debug("Querying attribute type...")
        attr_type = pm.getAttr(source_attr_full, typ=True)
        logging.debug("attr_type: {}".format(attr_type))

        # Attr Value
        logging.debug("Querying attribute value...")
        tmp_value = pm.getAttr(source_attr_full)
        value = tmp_value
        if attr_type in lib.MULTI_ATTRIBUTE_TYPES:
            if isinstance(tmp_value, list):
                value = tuple(tmp_value[0])
        logging.debug("value: {}".format(value))

        # Attr Default Value
        logging.debug("Querying default value...")
        default_value = pm.addAttr(source_attr_full, q=True, dv=True)
        logging.debug("default_value: {}".format(default_value))

        # Attr Parent
        logging.debug("Querying parent...")
        parent = pm.addAttr(source_attr_full, q=True, p=True)
        logging.debug("parent: {}".format(parent))

        logging.debug("Adding:")
        logging.debug("attribute name: {}".format(source_attr))
        logging.debug("type: {}".format(attr_type))
        logging.debug("on item: {}".format(destination_item))

        new_attr = None
        if parent == source_attr:
            if attr_type != 'string':
                pm.addAttr(
                    destination_item,
                    ln=source_attr,
                    at=attr_type)
                new_attr = pm.Attribute('{}.{}'.format(
                    destination_item, source_attr))

                if attr_type in lib.MULTI_ATTRIBUTE_TYPES:
                    logging.debug(
                        "[!] : source_attr_full '{}' is a multi attribute."
                        " Querying children...".format(source_attr_full)
                    )
                    source_sub_attrs = pm.listAttr(
                        source_attr_full,
                        m=True
                    )
                    if source_sub_attrs[0] == source_attr:
                        source_sub_attrs.pop(0)

                    for source_sub_attr in source_sub_attrs:
                        source_sub_attr_full = (
                            '{}.{}'.format(source_item, source_sub_attr))

                        # Sub Attr Type
                        logging.debug("Querying sub attribute type...")
                        sub_attr_type = pm.getAttr(
                            source_sub_attr_full, typ=True
                        )
                        logging.debug("sub_attr_type: {}".format(
                            sub_attr_type))

                        logging.debug("Adding:")
                        logging.debug(
                            "attribute name: {}".format(source_sub_attr)
                        )
                        logging.debug("type: {}".format(sub_attr_type))
                        logging.debug("on item: {}".format(destination_item))

                        logging.debug("with parent: {}".format(source_attr))

                        pm.addAttr(
                            destination_item,
                            ln=source_sub_attr,
                            at=sub_attr_type,
                            p=source_attr)
                        new_sub_attr = pm.Attribute('{}.{}'.format(
                            destination_item, source_sub_attr))

            elif attr_type == 'string':
                pm.addAttr(destination_item, ln=source_attr, dt=attr_type)
                new_attr = pm.Attribute('{}.{}'.format(
                    destination_item, source_attr))
            else:
                RuntimeError('No attribute could be created.')

        if pm.objExists(new_attr):
            logging.debug("Added new attr: {}".format(new_attr))
            new_attr.set(cb=True, k=True)

            if copy_value:
                logging.debug(
                    "Copying value {} on attr of type '{}'...".format(
                        value, attr_type))
                if attr_type == 'string':
                    new_attr.set(value, type='string')
                elif attr_type in lib.MULTI_ATTRIBUTE_TYPES:
                    new_attr.set(*value)
                    # pm.setAttr(
                    #     destination_attr_full, *value)
                else:
                    new_attr.set(value)

    destination_attrs = get_item_attrs(destination_item)
    list_tools.compare_attribute_lists(source_attrs, destination_attrs)


def split_attr(attr):
    """
    Split Attr.

    Return a list containing single children attributes from any given
    attr example: xxx.rotate --> [xxx.rotateX, xxx.rotateY, xxx.rotateZ].
    """
    logging.debug('attr: {}'.format(attr))

    elementary_attrs = []
    object_name = attr.split('.')[0]
    attr_type = pm.getAttr(attr, type=True)
    if attr_type in lib.MULTI_ATTRIBUTE_TYPES:
        children_attrs = pm.listAttr(attr, c=True)[1:]
        # logging.debug('children_attrs:')
        for c_attr in children_attrs:
            # logging.debug('    - {}'.format(c_attr))
            e_attr = '{}.{}'.format(object_name, c_attr)
            # logging.debug('e_attr: {}'.format(e_attr))
            elementary_attrs.append(e_attr)
    else:
        elementary_attrs.append(attr)
    logging.debug('elementary_attrs:')
    for e_attr in elementary_attrs:
        logging.debug('    - {}'.format(e_attr))
    return elementary_attrs


def connect_attribute(source_attr, dest_attr, force=False):
    """Connect Attribute."""
    logging.debug(
        "Connecting '{}' -> '{}'".format(source_attr, dest_attr))
    source_split_attr = split_attr(source_attr)
    dest_split_attr = split_attr(dest_attr)
    if len(source_split_attr) != len(dest_split_attr):
        raise IndexError(
            'Different amounts of elementary attrs have been found'
            ' for source ({}) and destination ({}) attrs!'
            .format(source_attr, dest_attr))
    for src_at, dest_at in zip(source_split_attr, dest_split_attr):
        pm.connectAttr(src_at, dest_at, force=force)


def shadow_connect_attr(source_attr, dest_attr, force=False):
    """
    Set dest_attr's value with source_attr's value without connecting them.
    """
    value = pm.getAttr(source_attr)

    locked = pm.getAttr(dest_attr, lock=True)
    if locked and force:
        logging.debug(
            "{}dest_attr '{}' is Locked."
            .format(' ' * 5 * 4, dest_attr))
        if force:
            logging.debug(
                "{}Unlocking '{}'..."
                .format(' ' * 6 * 4, dest_attr))
            pm.setAttr(dest_attr, lock=False)
            logging.debug(
                "{}Updating '{}' -> '{}'"
                .format(' ' * 6 * 4, source_attr, dest_attr))
            pm.setAttr(dest_attr, value)
            logging.debug(
                "{}Relocking '{}'..."
                .format(' ' * 6 * 4, dest_attr))
            pm.setAttr(dest_attr, lock=True)

    if not locked:
        logging.debug(
            "Updating '{}' -> '{}'".format(source_attr, dest_attr))
        pm.setAttr(dest_attr, value)


def disconnect_attr(source_attr, dest_attr):
    """Dictonnect Attribute."""
    pm.disconnectAttr(source_attr, dest_attr)


def treat_attributes(source_attrs, dest_attrs, action, force=False):
    """
    Treat Attribute by applying on of the specified following actions.

    Actions:
        - connect
        - update
        - disconnect
    """
    if not source_attrs:
        logging.debug("sources_attrs is empty.")
    if not dest_attrs:
        logging.debug("dest_attrs is empty.")

    for source_attr, dest_attr in zip(source_attrs, dest_attrs):
        logging.debug("source_attr '{}'".format(source_attr))
        logging.debug("dest_attr '{}'".format(dest_attr))
        logging.debug(
            "Checking if both attributes exist '{}' -> '{}'"
            .format(source_attr, dest_attr))
        if pm.objExists(source_attr) and pm.objExists(dest_attr):
            if action == 'connect':
                connect_attribute(source_attr, dest_attr)
            elif action == 'update':
                shadow_connect_attr(source_attr, dest_attr, force=force)
            elif action == 'disconnect':
                disconnect_attr(source_attr, dest_attr)
            else:
                logging.error(
                    "Unrecognized action '{}'.".format(action))


@decorators.undoable
def break_connections(attr, source=True, destination=False, silent=False):
    """Break connections for specified attribute."""
    logging.debug('breaking connections on attr: {}...'.format(attr))
    connections = pm.listConnections(
        attr, p=True, source=source, destination=destination)
    # stored_value = pm.getAttr(attr)
    if not connections:
        if not silent:
            logging.warning('No connection found.')
        return
    for connection in connections:
        logging.debug('{}- {}'.format(SPACE, connection))
        pm.disconnectAttr(connection, attr)
        connection_type = pm.objectType(connection)
        logging.debug(
            '{} checking connection type ({})...'.format(
                SPACE * 2, connection_type))
        if connection_type == 'animCurveTL':
            logging.debug(
                '{}Removing useless anim curve...'.format(SPACE * 3))
            pm.delete(connection.split('.')[0])
        else:
            logging.debug(
                '{}connection_type {} != from {}.'.format(
                    SPACE * 3, connection_type, 'animCurveTL'))


def connect_attributes(source_attrs, dest_attrs, force=False):
    """Connect attributes."""
    treat_attributes(source_attrs, dest_attrs, 'connect', force=force)


def update_attributes(source_attrs, dest_attrs):
    """Update attributes."""
    treat_attributes(source_attrs, dest_attrs, 'update')


def report_attributes(
        src_item, attrs, dest_item, custom_name='', explicit_long_name=True):
    """
    Report Attribute.

    - duplicate attribute onto dest item
    - Copy it's value
    - re-connecting it from the new dest attribute
    """
    logging.info('src_item: {}'.format(src_item))
    logging.info('attrs: {}'.format(attrs))
    logging.info('dest_item: {}'.format(dest_item))
    for source_attr in attrs:
        logging.info('{}- {}'.format(SPACE, source_attr))
        if type(source_attr) is not pm.Attribute:
            source_attr = pm.Attribute(str(src_item) + '.' + str(source_attr))
            # raise RuntimeError(
            #     'source attribute {} was expected to be of type {}. Got {} '
            #     'instead.'.format(
            #         source_attr, pm.Attribute, type(source_attr)))
        # if '.' not in source_attr:
        #     logging.debug(
        #         "{}Creating new '{}' attribute on dest_item...".format(
        #             SPACE * 2, source_attr))
        #     full_src_attribute = '.'.join([src_item, source_attr])
        #     if not pm.objExists(full_src_attribute):
        #         raise RuntimeError(
        #             'Given attr {} does not exist.'.format(full_src_attribute))
            # attr_long_name = source_attr
            # if explicit_long_name:
            #     logging.debug(
            #         '{}Getting explicit long name...'.format(SPACE * 3))
            #     src_item_short = src_item.split('|')[-1]
            #     logging.debug(
            #         '{}src_item_short: {}'.format(SPACE * 3, src_item_short))
            #     attr_long_name = '_'.join([src_item_short, source_attr])
            #     if custom_name:
            #         attr_long_name = '_'.join([custom_name, source_attr])
        logging.info('{}source_attr: {} ({})'.format(
            SPACE * 2, source_attr, source_attr.type()))
        if source_attr.type() not in ('TdataCompound',):
            # new_leader_attr = add_attr(
            #     dest_item,
            #     source_attr.type(),
            #     # ln=pm.attributeName(source_attr, long=True),
            #     ln=source_attr.attrName(longName=True, includeNode=False),
            #     nn=source_attr.attrName(longName=False, includeNode=False),
            #     en=pm.addAttr(source_attr, q=True, en=True),
            #     dv=pm.addAttr(source_attr, q=True, dv=True)
            #     # dv=source_attr.get()
            # )

            kwargs = {}
            for _ in (
                    'ln', 'nn', 'at', 'dt', 'en', 'keyable',
                    'minValue', 'hnv', 'maxValue', 'hxv', 'dv', 'parent'):
                query_args = {'q': True}
                query_args[_] = True
                try:
                    value = pm.addAttr(source_attr, **query_args)
                    if _ == 'parent' and \
                            value.attrName(includeNode=True) == \
                            source_attr.attrName(includeNode=True):
                        value = None
                    elif _ == 'dt' and value == 'TdataNumeric':
                        value = None
                except TypeError:
                    traceback.print_exc()
                    logging.warning(
                        "Unable to query initial value for {}, using ' '"
                        " instead".format(_))
                    value = ' '
                logging.info(
                    '{}{}: {} ({})'.format(SPACE * 3, _, value, type(value)))
                if value is not None:
                    kwargs[_] = value

            pprint.pprint(kwargs)

            pm.addAttr(dest_item, **kwargs)
            # new_leader_attr = add_attr(
            #     dest_item,
            #     attr_type=source_attr.type(),
            #     ln=ln,
            #     nn=nn,
            #     dt=dt,
            #     at=at,
            #     en=en,
            #     min_value=min_value,
            #     max_value=max_value,
            #     dv=dv,
            #     parent=parent,
            # )
            new_leader_attr = pm.Attribute(
                '{}.{}'.format(dest_item, source_attr.attrName()))
            if source_attr.get(lock=True):
                new_leader_attr.set(lock=True)
            else:
                new_leader_attr.set(source_attr.get())
            pm.connectAttr(new_leader_attr, source_attr)
        # else:
        #     raise RuntimeError(
        #         "{}Multi Attributes containing '.' are Ignored.".format(
        #             SPACE * 2))


def treat_similar_attributes(
        source_item,
        destination_item,
        action,
        search=(''),
        replace=('')):
    """Treat similar attributes."""
    logging.debug('source_item: {}'.format(source_item))
    logging.debug('destination_item: {}'.format(destination_item))

    # source_attributes
    source_attributes = get_item_attrs(
        source_item, ignore_parents_for_multi=True)
    logging.debug('source_attributes: {}'.format(source_attributes))

    destination_attributes = get_item_attrs(destination_item)
    logging.debug('destination_attributes: {}'.format(destination_attributes))

    # matching_attributes
    logging.debug('Looking for matching_attributes...')
    matching_attributes = list_tools.get_matching_items(
        source_attributes, destination_attributes
    )
    logging.debug("matching_attributes: '{}'".format(matching_attributes))

    # mismatching_attributes
    logging.debug('Looking for mismatching_attributes...')
    zipped_mismatch_attrs = list_tools.get_mismatching_items(
        source_attributes, destination_attributes)
    mismatching_attributes1, missmatching_attributes2 = zipped_mismatch_attrs
    logging.debug(
        "mismatching_attributes1: '{}'".format(mismatching_attributes1))
    logging.debug(
        "missmatching_attributes2: '{}'".format(missmatching_attributes2))

    source_attributes = list(matching_attributes)
    destination_attributes = list(matching_attributes)

    if mismatching_attributes1 and missmatching_attributes2:
        # alt_attributes
        alt_attributes1, alt_attributes2 = list_tools.get_alt_items(
            mismatching_attributes1,
            missmatching_attributes2,
            search,
            replace
        )
        logging.debug('alt_attributes1: {}'.format(alt_attributes1))
        logging.debug('alt_attributes2: {}'.format(alt_attributes2))

        # source_attributes
        source_attributes.extend(alt_attributes1)

        # destination_attributes
        destination_attributes.extend(alt_attributes2)

    logging.debug('source_attributes: {}'.format(source_attributes))
    logging.debug('destination_attributes: {}'.format(destination_attributes))

    # raise NameError("tmp Debug.")

    if len(source_attributes) != len(destination_attributes):
        raise IndexError(
            "source_attributes ({}) and destination_attributes ({})"
            "have different lengths"
            .format(len(source_attributes), len(destination_attributes))
        )

    if action == 'connect':
        # connect_attributes
        connect_attributes(
            [source_item + '.' + attr for attr in source_attributes],
            [destination_item + '.' + attr for attr in destination_attributes]
        )
    elif action == 'update':
        update_attributes(
            [source_item + '.' + attr for attr in source_attributes],
            [destination_item + '.' + attr for attr in destination_attributes]
        )


def connect_similar_attributes(
    source_item,
    destination_item,
    search=(''),
    replace=('')
):
    """Connect similar attributes."""
    treat_similar_attributes(
        source_item,
        destination_item,
        'connect',
        search=search,
        replace=replace)


def update_similar_attributes(
        source_item,
        destination_item,
        search=(''),
        replace=('')):
    """Update similar attributes."""
    treat_similar_attributes(
        source_item,
        destination_item,
        'update',
        search=search,
        replace=replace)


def lock_attributes(attributes, lock=True, keyable=False, channelBox=True):
    """Lock Attributes."""
    if not attributes:
        raise NameError("No attribute given.")
    for attribute in attributes:
        if pm.objExists(attribute) == 0:
            raise NameError("attribute {} doesn't exist".format(attribute))

        logging.debug(
            "Locking attribute '{}' (lock={}, keyable={}, channelBox={})"
            .format(attribute, lock, keyable, channelBox))
        pm.setAttr(
            attribute, lock=lock, keyable=keyable, channelBox=channelBox)


def get_attr_variations(item=None, attr=None, time_range=None, time_step=1):
    """
    Get Att Variations.

    function that returns the variation on an attribute's value over time_range
    by time_step (which is set to 1 by default).
    """
    if not time_range:
        logging.warning('Need to specify a time_range.')
        return None

    if not time_step:
        logging.warning('Need to specify a time_step.')
        return None

    if not item:
        logging.warning('Need to specify an item.')
        return None

    if not attr:
        logging.warning('Need to specify an attr.')
        return None

    attribute = '.'.join([item, attr])
    if not pm.objExists(attribute):
        logging.warning('attribute {} does not exist'.format(attribute))
        return None

    min_time = time_range[0]
    max_time = time_range[1]

    scaled_min_time = int(min_time * 100)
    scaled_max_time = int(max_time * 100)

    attr_values = []
    for scaled_time in range(scaled_min_time, scaled_max_time):
        logging.debug('scaled_time: {}'.format(scaled_time))
        time = float(scaled_time) / 100
        logging.debug('time: {}'.format(time))
        attr_values.append(pm.getAttr(attribute, time=time))

    max_value = max(attr_values)
    min_value = min(attr_values)
    variation_delta = max_value - min_value

    print(
        "within the time range {} - {}, attribute {} hax a max variation of {}"
        .format(min_time, max_time, attribute, variation_delta))

    return variation_delta


def set_attr_value(attr, value):
    settings = {}
    if pm.getAttr(attr, type=True) == 'string':
        settings['type'] = 'string'
    logging.debug('Setting value: {}...'.format(value))
    pm.setAttr(attr, value, **settings)
    return pm.getAttr(attr)


def update_attr(full_attr, value, replace=True):
    """
    Update Attr.

    Check if given attr exists and creates it if not, and then sets it's value
    to given value.
    """
    logging.debug('full_attr: {}'.format(full_attr))

    if not pm.objExists(full_attr):
        logging.debug('{}Creating attr...'.format(SPACE))
        item, attr_name = full_attr.split('.')
        value_type = type(value)
        if value_type in (str, unicode):
            attr = add_attr(item, 'string', attr_name)
            if not replace:
                value = ';'.join([pm.getAttr(full_attr), value])

        elif value_type is float:
            attr = add_attr(item, 'double', attr_name)
        else:
            raise TypeError(
                "Unable to guess attribute type from value_type '{}'.".format(
                    value_type))
    else:
        attr = full_attr
    logging.debug('attr: {}'.format(attr))

    # Update
    logging.debug("{}Setting value '{}'...".format(SPACE, value))
    if replace:
        new_value = set_attr_value(attr, value)
    logging.debug("{}new_value: {}".format(SPACE, new_value))


def set_default_value(attribute, new_value):
    """Set DEfault Value."""
    if not pm.objExists(attribute):
        raise NameError("attribute '{}' doesn't exist.")
    pm.addAttr(attribute, e=True, dv=new_value)
    return True


def get_default_value(attribute, new_value):
    """Set DEfault Value."""
    if not pm.objExists(attribute):
        raise NameError("attribute '{}' doesn't exist.")
    return pm.addAttr(attribute, q=True, dv=new_value)


def randomize_selection(
        tx=None, ty=None, tz=None,
        rx=None, ry=None, rz=None,
        sx=None, sy=None, sz=None):
    """
    Randomize Selection.

    Function that applyies randoms values on queried transform attributes
    All are off by default.
    """
    items = pm.ls(sl=True, type='transform')
    pm.select(clear=True)
    print items

    for item in items:
        translates = pm.xform(item, ws=True, q=True, t=True)
        rotates = pm.xform(item, ws=True, q=True, ro=True)
        scales = pm.xform(item, ws=True, q=True, s=True)

        if tx:
            translates[0] = random.randrange(tx)
        if ty:
            translates[1] = random.randrange(ty)
        if tz:
            translates[2] = random.randrange(tz)
        if rx:
            rotates[0] = random.randrange(rx)
        if ry:
            rotates[1] = random.randrange(ry)
        if rz:
            rotates[2] = random.randrange(rz)
        if sx:
            scales[0] = random.randrange(sx)
        if sy:
            scales[0] = random.randrange(sy)
        if sz:
            scales[0] = random.randrange(sz)

        print("Applying translates {} to item {}").format(translates, item)
        print("Applying rotates {} to item {}").format(rotates, item)
        print("Applying scales {} to item {}").format(scales, item)

        pm.xform(item, ws=True, t=translates)
        pm.xform(item, ws=True, ro=rotates)
        pm.xform(item, ws=True, s=scales)


def reverse_attributes(attribute1, attribute2):
    """
    Link attribute1 to attribute2.

    such as:
        attribute2 = 1-attribute1.
    """
    attributes = [attribute1, attribute2]
    for input_attribute in attributes:
        if not pm.objExists(input_attribute):
            print(
                "Error: Given attribute ({}) doesn't exist"
                .format(input_attribute))
            return

    base_name = attribute1.split('.', 2)[1]

    reverse = pm.createNode(
        'reverse', name='{}_reverse'.format(base_name))

    pm.connectAttr(attribute1, '{}.inputX'.format(reverse))
    pm.connectAttr('{}.outputX'.format(reverse), attribute2)


def check_anim_controllers_list(anim_controllers=[]):
    """Check anim controllers list."""
    # Check given anim_controllers' list
    if not anim_controllers:
        logging.debug(
            "{}Error: No anim controller was provided.".format(SPACE * 2))
        return 0

    for anim_controller in anim_controllers:
        logging.debug('{}{}'.format(SPACE * 2, anim_controller))

    return 1


def restore_default_values(anim_controllers):
    """Restore Default Values."""
    # Check given anim_controllers' list
    if not check_anim_controllers_list(anim_controllers=anim_controllers):
        raise RuntimeError('No anim_controller was provided.')

    # Store Every Attribute's Default Value ###
    logging.debug(
        "{}Restoring Every Attribute's Default Value...".format(SPACE))

    logging.debug('{}anim_controllers: {}'.format(SPACE, anim_controllers))
    apply_resetAttribut(listObj=anim_controllers)
    logging.debug("{}Done.".format(SPACE * 1))


def show_item_joint_orient(item, keyable=True):
    """Show item joint orient."""
    for axis in 'xyz':
        pm.setAttr('{}.jo{}'.format(item, axis), k=keyable)


@decorators.undoable
def show_items_joint_orient(items, keyable=True):
    """Show items joint orient."""
    for item in items:
        show_item_joint_orient(item, keyable=keyable)
