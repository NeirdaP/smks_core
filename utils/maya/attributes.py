"""Attributes Module."""
from smks_core.logging import LOGGER, SPACE, Indent
import maya.cmds as mc
import pymel.core as pm
import pprint
# import traceback
from six import string_types
import random
from .lib import MULTI_ATTRIBUTE_TYPES, AXES
from .lib import MULTI_TO_SIMPLE_TYPES
from smks_core.utils.python import list_tools
from smks_core.utils.maya import decorators
from smks_core.utils.maya import pymel_tools


def get_multi_smart_dv(dv):
    """
    :return: return a 3 list of three times given dv if it's a float and dv
    otherwise
    :rtype: list
    """
    smart_dvs = []
    if isinstance(dv, (list, tuple)):
        if len(dv) not in (1, 3):
            raise ValueError(
                'Length of default values list should be either 1 or 3. Got {}'
                    .format(len(dv)))
        # smart_dvs.append(list(dv))
        for value in dv:
            smart_dvs.append(value)
    elif isinstance(dv, (float, int)):
        smart_dvs = [dv] * 3
    return smart_dvs


def format_dv(attr_type, dv):
    """
    Return given dv value of the appropriate python type based on given maya
    attr_type and pymel mapped types.
    """
    LOGGER.debug('Formating dv "{}" of type "{}"...'.format(dv, type(dv)))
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
            attr_type, list(mapped_types.keys())))
    python_type = mapped_types.get(attr_type)
    return python_type if python_type is None else python_type(dv)


def get_attr_names(item, attrs_args):
    """
    Given a list of attr_args (Maya Args), adds attributes to given item
    """
    attr_names = []
    for args in attrs_args:
        LOGGER.debug("{}mc.addAttr('{}', **{})".format(SPACE * 2, item, args))
        mc.addAttr(item.name(), **args)
        attr_name = '{}.{}'.format(item, args.get('ln'))
        LOGGER.debug('{}Added attr: {} ({})'.format(
            SPACE * 2, attr_name, mc.objExists(attr_name)))
        attr_names.append(attr_name)

    for _ in attr_names:
        LOGGER.debug('{}- {}'.format(SPACE, _))
    return attr_names


# @decorators.undoable
def add_attr(
        item, attr_type, ln, nn=None, dt=None, at=None, en=None,
        min_value=None, max_value=None, dv=None, parent=None, children=[],
        indent=0):
    """
    Add a new Maya custom attr to given item.
    :param item: maya item
    :param attr_type: maya attribute type
    :param ln: long name of the new attribute
    :param nn: nice name of the new attribute (optional)
    :param dt: data type (optional)
    :param at: attribute type (optional)
    :param en: enum sequence string (using ':' separators)
    :param min_value: minimum value (optional)
    :param max_value: maximum value (optional)
    :param dv: default value (optional)
    :type dv: attr_type
    :param parent: parent attribute
    :type parent: Maya attribute
    :param children: list of children attributes
    :type children: list
    :param indent: amount of 4 spaces block to add to logging
    :type indent: int
    :raise NameError: if item already has an attribute named ln
    argument is empty
    :raise NameError: if given ln argument is empty
    :raise TypeError: if given ln argument is not of string_types

    :return: new custom attribute
    :rtype: pm.nt.Attribute
    """
    LOGGER.debug('item: {}'.format(item))
    LOGGER.debug('attr_type: {}'.format(attr_type))
    LOGGER.debug('ln: {}'.format(ln))
    LOGGER.debug('nn: {}'.format(nn))
    LOGGER.debug('dt: {}'.format(dt))
    LOGGER.debug('at: {}'.format(at))
    LOGGER.debug('en: {}'.format(en))
    LOGGER.debug('min_value: {}'.format(min_value))
    LOGGER.debug('max_value: {}'.format(max_value))
    LOGGER.debug('dv: {}'.format(dv))
    LOGGER.debug('parent: {}'.format(parent))
    LOGGER.debug('children: {}'.format(children))

    ind = Indent(indent)
    if not item:
        raise ValueError('Expected an item, got: {}'.format(item))
    if not isinstance(item, pm.PyNode):
        raise TypeError('Expected an item of type PyNode, got: {}'.format(
            type(item)))
    if pm.objExists('{}.{}'.format(item, ln)):
        raise NameError('An attribute named {}.{} already exists'.format(
            item, ln))
    if not ln:
        raise NameError('Expected an attribute long name, got {}.'.format(ln))
    if not isinstance(ln, string_types):
        raise TypeError('Expected a string long name, got {}'.format(type(ln)))

    for forbidden_character in '.|':
        if forbidden_character in ln:
            raise NameError(
                "Attribute long name '{}' contains forbidden character '{}'"
                .format(ln, forbidden_character))

    smart_types = [attr_type]
    smart_lns = [ln]
    smart_nns = [nn] if nn else []
    smart_dvs = []

    # Multi Attributes --------------------------------------------------------
    if attr_type in MULTI_ATTRIBUTE_TYPES:
        # attr_type needs to change for children
        LOGGER.debug('attr_type {} is in MULTI_ATTRIBUTE_TYPES {}'.format(
            attr_type, MULTI_ATTRIBUTE_TYPES))
        # simple_type = 'double'
        simple_type = MULTI_TO_SIMPLE_TYPES.get(attr_type)
        LOGGER.info('Simple type for {} is: {}'.format(attr_type, simple_type))
        if simple_type in attr_type:
            for i in range(3):
                smart_types.append(simple_type)
                LOGGER.debug('{}- Adding {} to smart_types...'.format(
                    ind.nt(1), simple_type))
        else:
            default_type = 'bool'
            LOGGER.debug('children:')
            for child in children:
                LOGGER.debug('{}- {}'.format(ind.nt(1), child))
            for child in children:
                LOGGER.debug('{}- Adding {} to smart_types...'.format(
                    ind.nt(1), default_type))
                smart_types.append(default_type)

        LOGGER.debug('smart_types:')
        for smart_type in smart_types:
            LOGGER.debug('{}- {}'.format(ind.nt(1), smart_type))

        # ln needs to change for children -------------------------------------
        if not children:
            for axis in AXES:
                smart_lns.append('{}{}'.format(ln, axis))
                if nn:
                    smart_nns.append('{}{}'.format(nn, axis))
        else:
            for child in children:
                # smart_lns.append('{}{}'.format(ln, child))
                smart_lns.append('{}'.format(child))
                if nn:
                    # smart_nns.append('{}{}'.format(nn, child))
                    smart_nns.append('{}'.format(child))

        if len(smart_lns) != len(smart_types):
            LOGGER.warning('smart_lns:')
            for smart_ln in smart_lns:
                LOGGER.warning('{}- {}'.format(ind.nt(1), smart_ln))
            LOGGER.warning('smart_types:')
            for smart_type in smart_types:
                LOGGER.warning('{}- {}'.format(ind.nt(1), smart_type))
            raise RuntimeError(
                'Amounts of longs names ({}) and types ({}) do not match!'
                .format(len(smart_lns), len(smart_types)))

        smart_dvs = get_multi_smart_dv(dv) if dv else []
    else:
        # string attributes
        if dv is not None:
            smart_dvs.append(format_dv(attr_type, dv))

    # Print smart_dvs ---------------------------------------------------------
    LOGGER.info('smart_dvs:')
    for dv in smart_dvs:
        LOGGER.info("{}- '{}' ({})".format(SPACE, dv, type(dv)))

    # Define new attributes arguments list ------------------------------------
    attrs_args = []
    smart_parent = parent
    lock = False
    for n, (smart_type, smart_ln) in enumerate(zip(smart_types, smart_lns)):
        LOGGER.info('{}smart_type: {}'.format(ind.nt(1), smart_type))
        LOGGER.info('{}n: {}'.format(ind.nt(1), n))
        args = {
            'ln': smart_ln,
            'keyable': True,
        }

        if smart_nns:
            args['nn'] = smart_nns[n]

        if smart_type in (
                'bool',
                'short',
                'short3',
                'long',
                'long3',
                'float',
                'float3',
                'double',
                'double3',
                'enum',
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

            if smart_type in MULTI_ATTRIBUTE_TYPES:
                smart_parent = smart_ln
            else:
                if len(smart_dvs):
                    # Need to ignore first smart_type which is multi
                    args['dv'] = smart_dvs[n - 1]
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
        elif smart_type in ('compound', ):
            args['at'] = 'bool'
        else:
            raise TypeError("Unrecognized smart_type '{}'.".format(
                smart_type))

        # Print args ----------------------------------------------------------
        for key, value in args.items():
            LOGGER.debug('{}{}: {}'.format(SPACE, key, value))

        attrs_args.append(args)

    # Create all Attributes in a row (because of maya API) and list them all --
    LOGGER.debug('Creating {} attribute{}...'.format(
        len(attrs_args), 's' * (len(attrs_args) > 1)))
    LOGGER.debug('{}attrs_args:'.format(SPACE))
    # pprint.pprint(attrs_args)
    # for attr_args in attrs_args:
    #     for key, value in attr_args:
    #         LOGGER.info('{}- {}: {}'.format(SPACE * 3, key, value))

    attr_names = get_attr_names(item, attrs_args)

    # Check attributes and set default value and lock state -------------------
    new_attrs = []
    for attr_name in attr_names:
        LOGGER.debug('pm.objExists({}): {}'.format(
            attr_name, pm.objExists(attr_name)))
        new_attr = pm.Attribute(attr_name)
        LOGGER.debug('new_attr: {}'.format(new_attr))
        new_attrs.append(new_attr)

    for new_attr in new_attrs:
        if not pm.objExists(new_attr):
            raise RuntimeError('Could not create attribute {}'.format(
                new_attr))

    # Default Value -------------------------------------------------
    if smart_dvs:
        LOGGER.info('smart_dvs: {}'.format(smart_dvs))

        # if len(new_attrs) > 1:
        #     new_parent_attr = new_attrs[0]
        #     attr_type = pm.getAttr(new_parent_attr, typ=True)
        #     LOGGER.info('attr_type: {}'.format(attr_type))
        #     # if attr_type in MULTI_ATTRIBUTE_TYPES:
        #     if not isinstance(smart_dvs, (list, tuple)):
        #         raise TypeError(
        #             'Expected a list or tuple smart_dvs, since new_attrs is a '
        #             'multi attribute of type ({}), got {}'.format(
        #                 attr_type, type(smart_dvs)))
        #     # mc.setAttr(new_attr.name(), *smart_dvs, **kwargs)
        new_attrs[0].set(*smart_dvs)

    # Lock state ----------------------------------------------
    kwargs = {'lock': lock}
    for new_attr in new_attrs:
        if not pm.objExists(new_attr):
            raise RuntimeError('Could not create attribute {}'.format(
                new_attr))
        LOGGER.info('Setting kwargs: {} on {}'.format(kwargs, new_attr))
        new_attr.set(**kwargs)

        # if len(smart_dvs):
        #     LOGGER.info('{}Setting {} default value{}...'.format(
        #         SPACE, len(smart_dvs), 's' * (len(smart_dvs) > 1)))
        #     if len(smart_dvs) != len(smart_types) - 1:
        #         raise IndexError(
        #             'smarts_dvs and smart_types should have n - 1 lengths, '
        #             'got: {} {} lengths'.format(
        #                 len(smart_dvs), len(smart_types)))
        #     for sd, smart_dv in enumerate(smart_dvs):
        #         LOGGER.info('{}- {}: {}'.format(SPACE * 2, sd, smart_dv))
        #         smart_type = smart_types[sd + 1]
        #         if new_attr.type() in ('string', ):
        #             LOGGER.info('{}(type {})'.format(SPACE * 3, smart_type))
        #             kwargs['type'] = smart_type
        #         else:
        #             LOGGER.debug('{}(non-string types))'.format(SPACE * 3))
        #
        #             min_value_check = pm.addAttr(new_attr, q=True,
        #                                          minValue=True)
        #             LOGGER.debug('min_value_check: {}'.format(min_value_check))
        #
        #             max_value_check = pm.addAttr(new_attr, q=True,
        #                                          maxValue=True)
        #             LOGGER.debug('max_value_check: {}'.format(max_value_check))
        #
        #             has_min = pm.addAttr(new_attr, q=True, hasMinValue=True)
        #             LOGGER.debug('has_min: {}'.format(has_min))
        #
        #             has_max = pm.addAttr(new_attr, q=True, hasMaxValue=True)
        #             LOGGER.debug('has_max: {}'.format(has_max))
        #
        #             if has_min and has_max:
        #                 if min_value_check > max_value_check:
        #                     raise ValueError(
        #                         'minValue {} is greater than maxValue {}'
        #                         .format(min_value_check, max_value_check))
        #
        #         LOGGER.info('smart_dv: {}'.format(smart_dv))
        #         LOGGER.info('kwargs: {}'.format(kwargs))
        #         new_attr.set(smart_dv, **kwargs)
        # else:
        #     LOGGER.info('kwargs: {}'.format(kwargs))
        #     new_attr.set(**kwargs)

    if not new_attrs:
        raise RuntimeError('No attribute was created.')
    new_attr = new_attrs[0]

    LOGGER.debug('Successfully Added {} attribute{}:'.format(
        len(new_attrs), 's' * len(new_attrs)))
    LOGGER.debug('{}- {}'.format(SPACE, new_attr))
    return new_attr


def add_separator(item, name):
    """Add a Separator Attribute to given item."""
    return add_attr(item, attr_type='separator', ln=name)


def get_item_attrs(
        item,
        ignore_parents_for_multi=False,
        short_names=False,
        unlocked=False,
        user_defined=False):
    """
    Get Item Attrs.

    Returns a list of given item's attributes
    Note: if optionnal 'ignore_parents_for_multi' argument is set to True,
    the returned list will never contain the multi attributes parent name
    (only it's children).
    """
    LOGGER.debug("item: {}".format(item))

    if pm.objExists(item) == 0:
        raise NameError("given item '{}' doesn't exist".format(item))
    raw_item_attrs = pm.listAttr(
        item,
        keyable=True,
        multi=False,
        shortNames=short_names,
        unlocked=unlocked,
        userDefined=user_defined,
        visible=True,
    )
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
        LOGGER.debug("item_attrs ({}):".format(len(item_attrs)))
        for item_attr in item_attrs:
            LOGGER.debug(item_attr)

    return item_attrs


def copy_attributes(source_item, destination_item, copy_value=False):
    """
    Copy attributes.

    From source_item to destination_item
    (and copies the value as well if argument is provided as 'True')
    """
    if pm.objExists(source_item) == 0:
        raise NameError(
            "source_item '{}' doesn't exist.".format(source_item))

    if pm.objExists(destination_item) == 0:
        return
        raise NameError(
            "destination_item '{}' doesn't exist.".format(destination_item))

    # source_attrs = pm.listAttr(source_item, ud=True, m=False)
    source_attrs = get_item_attrs(source_item)
    if not source_attrs:
        msg = 'No source_attrs found from source_item {}.'.format(source_item)
        LOGGER.error(msg)
        raise RuntimeError(msg)

    # output = None
    for source_attr in source_attrs:
        LOGGER.debug("")
        LOGGER.debug("source_attr: {}".format(source_attr))

        source_attr_full = '.'.join([source_item, source_attr])
        # Attr Type
        LOGGER.debug("Querying attribute type...")
        attr_type = pm.getAttr(source_attr_full, typ=True)
        LOGGER.debug("attr_type: {}".format(attr_type))

        # Attr Value
        LOGGER.debug("Querying attribute value...")
        tmp_value = pm.getAttr(source_attr_full)
        value = tmp_value
        if attr_type in MULTI_ATTRIBUTE_TYPES:
            if isinstance(tmp_value, list):
                value = tuple(tmp_value[0])
        LOGGER.debug("value: {}".format(value))

        # Attr Default Value
        LOGGER.debug("Querying default value...")
        default_value = pm.addAttr(source_attr_full, q=True, dv=True)
        LOGGER.debug("default_value: {}".format(default_value))

        # Attr Parent
        LOGGER.debug("Querying parent...")
        parent = pm.addAttr(source_attr_full, q=True, p=True)
        LOGGER.debug("parent: {}".format(parent))

        LOGGER.debug("Adding:")
        LOGGER.debug("attribute name: {}".format(source_attr))
        LOGGER.debug("type: {}".format(attr_type))
        LOGGER.debug("on item: {}".format(destination_item))

        new_attr = None
        if parent == source_attr:
            if attr_type != 'string':
                pm.addAttr(
                    destination_item,
                    ln=source_attr,
                    at=attr_type)
                new_attr = pm.Attribute('{}.{}'.format(
                    destination_item, source_attr))

                if attr_type in MULTI_ATTRIBUTE_TYPES:
                    LOGGER.debug(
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
                        LOGGER.debug("Querying sub attribute type...")
                        sub_attr_type = pm.getAttr(
                            source_sub_attr_full, typ=True
                        )
                        LOGGER.debug("sub_attr_type: {}".format(
                            sub_attr_type))

                        LOGGER.debug("Adding:")
                        LOGGER.debug(
                            "attribute name: {}".format(source_sub_attr)
                        )
                        LOGGER.debug("type: {}".format(sub_attr_type))
                        LOGGER.debug("on item: {}".format(destination_item))

                        LOGGER.debug("with parent: {}".format(source_attr))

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
            LOGGER.debug("Added new attr: {}".format(new_attr))
            new_attr.set(cb=True, k=True)

            if copy_value:
                LOGGER.debug(
                    "Copying value {} on attr of type '{}'...".format(
                        value, attr_type))
                if attr_type == 'string':
                    new_attr.set(value, type='string')
                elif attr_type in MULTI_ATTRIBUTE_TYPES:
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
    LOGGER.debug('attr: {}'.format(attr))

    elementary_attrs = []
    object_name = attr.split('.')[0]
    attr_type = pm.getAttr(attr, type=True)
    if attr_type in MULTI_ATTRIBUTE_TYPES:
        children_attrs = pm.listAttr(attr, c=True)[1:]
        # LOGGER.debug('children_attrs:')
        for c_attr in children_attrs:
            # LOGGER.debug('    - {}'.format(c_attr))
            e_attr = '{}.{}'.format(object_name, c_attr)
            # LOGGER.debug('e_attr: {}'.format(e_attr))
            elementary_attrs.append(e_attr)
    else:
        elementary_attrs.append(attr)
    LOGGER.debug('elementary_attrs:')
    for e_attr in elementary_attrs:
        LOGGER.debug('    - {}'.format(e_attr))
    return elementary_attrs


def get_attr_kwargs(attr, indeot=0):
    ind = Indent(0)
    kwargs = {}
    for _ in (
            'ln', 'nn', 'at', 'dt', 'en', 'keyable',
            'minValue', 'hnv', 'maxValue', 'hxv', 'dv', 'parent'):
        query_args = dict()
        query_args[_] = True
        LOGGER.debug('{}- {}'.format(ind.nt(1), _))
        LOGGER.debug('{}query_args: {}'.format(ind.nt(2), query_args))
        try:
            LOGGER.debug(
                '{}pm.attributeQuery(\'{}\', n=\'{}\', , **{})'.format(
                    ind.nt(3), attr.attrName(), attr.node(), query_args))

            value = pm.attributeQuery(
                attr.attrName(), n=attr.node(), **query_args)

            LOGGER.debug('{}value: {}'.format(ind.nt(4), value))

            if _ == 'parent' and \
                    value.attrName(includeNode=True) == \
                    attr.attrName(includeNode=True):
                value = None
            elif _ == 'dt' and value == 'TdataNumeric':
                value = None
        except TypeError as e:
            LOGGER.warning(str(e))
            LOGGER.warning(
                "Unable to query initial value for {}, using None"
                " instead".format(_))
            # value = ' '
            value = None
        LOGGER.debug(
            '{}{}: {} ({})'.format(SPACE * 3, _, value, type(value)))
        if value is not None:
            kwargs[_] = value

    LOGGER.debug('{} kwargs:'.format(attr))
    pprint.pprint(kwargs)
    return kwargs


def update_kwargs_for_explicit_long_name(kwargs, explicit_label, indent=0):
    """
    Return an addAttr kwargs dict's ln value, using given explicit_label to
    avoid redundant attribute name
    :return: updated kwargs dict
    :rtype: dict
    """
    ind = Indent(indent)
    current_ln = kwargs.get('ln')
    LOGGER.debug('{}current_ln: {}'.format(ind.nt(2), current_ln))

    kwargs['ln'] = '{}_{}'.format(
        explicit_label,
        current_ln)

    LOGGER.debug('{}kwargs.get(\'ln\'): {}'.format(
        ind.nt(3), kwargs.get('ln')))
    return kwargs


def add_kwarg_attribute(dest_item, **kwargs):
    """
    Function that allows creating a new dynamic attribute with same keyword
    arguments as usually maya uses but returns the newly created attribute
    :return: new pymel attribute instamce
    :rtype: pm.Attribute
    """
    new_full_attr_name = '{}.{}'.format(dest_item, kwargs.get('ln'))
    if pm.objExists(new_full_attr_name):
        raise NameError('An attribute name {} already exists.'.format(
            new_full_attr_name))
    LOGGER.debug('pm.addAttr(\'{}\', **{})'.format(dest_item, kwargs))
    pm.addAttr(dest_item, **kwargs)
    new_attr = pm.Attribute(new_full_attr_name)
    LOGGER.debug('Returning new_attr \'{}\' ({}))'.format(
        new_attr, type(new_attr)))
    return new_attr


def report_attributes(
        src_item, attrs, dest_item, custom_name='', explicit_long_name=True,
        indent=0):
    """
    Report Attribute.

    - duplicate attribute onto dest item
    - Copy it's value
    - re-connecting it from the new dest attribute
    """
    ind = Indent(indent)
    LOGGER.debug('{}attrs: {}'.format(ind.nt(), attrs))
    # pymel_attrs = [pm.Attribute(attr) for attr in attrs]
    # LOGGER.debug('{}pymel_attrs: {}'.format(ind.nt(), pymel_attrs))
    LOGGER.debug('{}src_item: {}'.format(ind.nt(), src_item))
    LOGGER.debug('{}dest_item: {}'.format(ind.nt(), dest_item))
    for source_attr in attrs:
        LOGGER.debug('{}- {}'.format(ind.nt(1), source_attr))
        if not isinstance(source_attr, pm.Attribute):
            source_attr = pm.Attribute(str(src_item) + '.' + str(source_attr))

        LOGGER.debug('{}source_attr: {} ({})'.format(
            ind.nt(2), source_attr, source_attr.type()))
        if source_attr.type() not in ('TdataCompound',):
            kwargs = get_attr_kwargs(source_attr)

            if explicit_long_name:
                LOGGER.debug(
                    '{}explicit_long_name is {}, using source_item name in the'
                    ' new attribute name...'.format(
                        ind.nt(1), explicit_long_name))
                kwargs = update_kwargs_for_explicit_long_name(
                    kwargs, source_attr.node().shortName(stripNamespace=True))

            new_leader_attr = add_kwarg_attribute(
                dest_item, **kwargs)
            if source_attr.get(lock=True):
                new_leader_attr.set(lock=True)
            else:
                source_attr_value = source_attr.get()
                src_min_value = pm.addAttr(source_attr, q=True, minValue=True)
                min_value = pm.addAttr(new_leader_attr, q=True, minValue=True)
                LOGGER.debug('source_attr_value: {}'.format(source_attr_value))
                LOGGER.debug('source_attr.get(minValue=True): {}'.format(
                    min_value))
                LOGGER.debug('new_leader_attr.get(minValue=True): {}'.format(
                    min_value))
                new_leader_attr.set(source_attr_value)
            pm.connectAttr(new_leader_attr, source_attr)
            new_leader_attr.set(lock=False, channelBox=True)
            new_leader_attr.set(keyable=True)


def lock_attributes(attributes, lock=True, keyable=False, channelBox=True):
    """Lock Attributes."""
    if not attributes:
        raise NameError("No attribute given.")
    for attribute in attributes:
        if not pm.objExists(attribute):
            raise NameError("attribute {} doesn't exist".format(attribute))

        LOGGER.debug(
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
        LOGGER.warning('Need to specify a time_range.')
        return None

    if not time_step:
        LOGGER.warning('Need to specify a time_step.')
        return None

    if not item:
        LOGGER.warning('Need to specify an item.')
        return None

    if not attr:
        LOGGER.warning('Need to specify an attr.')
        return None

    attribute = '.'.join([item, attr])
    if not pm.objExists(attribute):
        LOGGER.warning('attribute {} does not exist'.format(attribute))
        return None

    min_time = time_range[0]
    max_time = time_range[1]

    scaled_min_time = int(min_time * 100)
    scaled_max_time = int(max_time * 100)

    attr_values = []
    for scaled_time in range(scaled_min_time, scaled_max_time):
        LOGGER.debug('scaled_time: {}'.format(scaled_time))
        time = float(scaled_time) / 100
        LOGGER.debug('time: {}'.format(time))
        attr_values.append(pm.getAttr(attribute, time=time))

    max_value = max(attr_values)
    min_value = min(attr_values)
    variation_delta = max_value - min_value

    print((
        "within the time range {} - {}, attribute {} hax a max variation of {}"
        .format(min_time, max_time, attribute, variation_delta)))

    return variation_delta


def set_attr_value(attr, value):
    settings = {}
    LOGGER.debug('Getting attr \'{}\' type...'.format(attr))
    attr_type = pm.getAttr(attr, type=True)
    LOGGER.debug('{}attr_type: \'{}\''.format(SPACE, attr_type))
    if attr_type == 'string':
        LOGGER.debug('{}Type string detected!'.format(SPACE * 2))
        settings['type'] = 'string'
    LOGGER.debug('Setting value: {}...'.format(value))
    pm.setAttr(attr, value, **settings)
    return pm.getAttr(attr)


def update_attr(full_attr, value, replace=True):
    """
    Update Attr.

    Check if given attr exists and creates it if not, and then sets it's value
    to given value.
    """
    LOGGER.debug('full_attr: {}'.format(full_attr))

    if not pm.objExists(full_attr):
        LOGGER.debug('{}Creating attr...'.format(SPACE))
        item, attr_name = full_attr.split('.')
        item = pymel_tools.get_pymel_item(item)

        value_type = type(value)
        if value_type in string_types:
            attr = add_attr(item, 'string', attr_name)
            if not replace:
                value = ';'.join([full_attr.get(), value])
        elif value_type is float:
            attr = add_attr(item, 'double', attr_name)
        else:
            raise TypeError(
                "Unable to guess attribute type from value_type '{}'.".format(
                    value_type))
    else:
        # attr = full_attr
        attr = full_attr
    attr = pm.Attribute(full_attr)
    LOGGER.debug('attr: {}'.format(attr))
    LOGGER.debug('attr_type: {}'.format(attr.type()))

    # Update
    LOGGER.debug("{}Setting value '{}'...".format(SPACE, value))
    if replace:
        new_value = set_attr_value(attr, value)
    LOGGER.debug("{}new_value: {}".format(SPACE, new_value))


def set_default_value(attribute, new_value):
    """Set Default Value."""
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
    LOGGER.info('items:')

    for item in items:
        LOGGER.info('- {}'.format(item))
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

        print(("Applying translates {} to item {}").format(translates, item))
        print(("Applying rotates {} to item {}").format(rotates, item))
        print(("Applying scales {} to item {}").format(scales, item))

        pm.xform(item, ws=True, t=translates)
        pm.xform(item, ws=True, ro=rotates)
        pm.xform(item, ws=True, s=scales)


def show_item_joint_orient(item, keyable=True):
    """Show item joint orient."""
    for axis in 'xyz':
        pm.setAttr('{}.jo{}'.format(item, axis), k=keyable)


@decorators.undoable
def show_items_joint_orient(items, keyable=True):
    """Show items joint orient."""
    for item in items:
        show_item_joint_orient(item, keyable=keyable)


def set_items_rotate_order_for_anim(items):
    """
    Function that prepares rotate order to be displayed in channel box but
    specifically non-keyable to ease animation process.
    """
    for item in items:
        pm.cutKey(item, at='ro')
        pm.setAttr('{}.rotateOrder'.format(item), lock=False, cb=True, k=False)


def get_alias_attr(attribute):
    """
    :return: Return the alias attribute if exists or return attribute itself
    :rtype: pm.Attribute
    """
    node = attribute.node()
    alias = pm.aliasAttr(attribute, q=True)
    alias_attr = attribute
    if alias:
        alias_attr = pm.Attribute('{}.{}'.format(node, alias))
    return alias_attr


def get_inMesh_attr(source_shape):
    """
    Return item's inMesh attribute
    Raise an error if given item has more than one shape
    :param source_shape: Maya shape node
    :return: given shape's inMesh attribute
    :rtype: pm.nt.Attribute
    """
    # source_shape = shapes.get_shape(item_transform)
    LOGGER.info('source_shape: {} (type: {})'.format(
        source_shape, type(source_shape)))
    return source_shape.inMesh


def get_outMesh_attr(source_shape):
    """
    Return item's outMesh attribute
    Raise an error if given item has more than one shape
    """
    # item_transform = pymel_tools.get_pymel_item(item_transform)
    # source_shape = shapes.get_shape(item_transform)
    return source_shape.outMesh
