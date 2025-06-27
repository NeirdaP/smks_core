from maya import cmds as mc

from pymel import core as pm
from pymel.core import Attribute, PyNode
from pymel.core.nodetypes import Transform

from smks_core.src.maya.nodes.attributes.constants import (MULTI_ATTRIBUTE_TYPES,
                                                           MULTI_TO_SIMPLE_TYPES)
from smks_core.src.maya.nodes.attributes.enums import (MayaAttributeType,
                                                       ExtendedAttributeType,
                                                       MayaAttrArg)
from smks_core.src.maya.pymel.virtual_instances.get import get_pymel_item
from smks_core.src.python.maths.constants import AXES
from smks_core.src.logging.constants import SPACE
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.logging.indent import Indent
from smks_core.src.exceptions import AttributeNameError


def get_attr_nice_name(ln):
    return ' '.join([_.capitalize() for _ in ln.split('_')])


def get_fixed_dv(default_value, min_value, max_value):
    """
    Return the closest value from default value that stays within the min,
    max range.
    Args:
        default_value:
        min_value:
        max_value:

    Returns:

    """
    fixed_dv = default_value
    if min_value:
        fixed_dv = max(fixed_dv, min_value)
    if max_value:
        fixed_dv = min(fixed_dv, max_value)
    return fixed_dv


def add_attr(item: [str, Transform],
             attr_type: MayaAttributeType,
             ln: str,
             nn: str=None,
             en: str=None,
             min_value: float=None,
             max_value: float=None,
             dv: float=None,
             parent: Attribute=None,
             children: list=None,
             keyable: bool=True,
             indent: int=0) -> Attribute:
    """
    Add a new Maya custom attr to given item.
    Args:
        item: maya item
        attr_type: maya attribute type
        ln: long name of the new attribute
        nn: nice name of the new attribute (optional)
        en: enum sequence string (using ':' separators)
        min_value: minimum value (optional)
        max_value: maximum value (optional)
        dv: default value (optional)
        parent: parent attribute
        children: list of children attributes
        keyable: make attribute keyable
        indent: amount of 4 spaces block to add to logging

    Returns:
        New custom attribute

    Raises:
        NameError: if item already has an attribute named ln
        NameError: if given ln argument is empty
        TypeError: if given ln argument is not of string_types
    """
    ind = Indent(indent)

    if not attr_type:
        raise TypeError(f'Expected an attribute type, got: {attr_type}.')
    if not item:
        raise ValueError(f'Expected an item, got: {item}')

    attr_name = f'{item}.{ln}'
    if pm.objExists(attr_name):
        raise AttributeNameError(f'An attribute named {attr_name} already '
                                 f'exists.')
    if not ln:
        raise NameError(f'Expected an attribute long name, got {ln}.')
    if not isinstance(ln, str):
        raise TypeError(f'Expected a string long name, got {type(ln)}.')

    for forbidden_character in '.|':
        if forbidden_character in ln:
            raise NameError(f"Attribute long name '{ln}' contains forbidden "
                            f"character '{forbidden_character}'")

    item = get_pymel_item(item)

    smart_types = [attr_type]
    smart_lns = [ln]
    smart_nns = [nn] if nn else []
    smart_dvs = []

    # Multi Attributes --------------------------------------------------------
    attr_length = 1
    if attr_type in MULTI_ATTRIBUTE_TYPES:
        assert isinstance(attr_type, str)
        # attr_type needs to change for children
        # simple_type = 'double'
        simple_type = MULTI_TO_SIMPLE_TYPES.get(attr_type)
        if attr_type[-1].isdigit():
            attr_length = int(attr_type[-1])
        if simple_type in attr_type:
            for i in range(attr_length):
                smart_types.append(simple_type)
        else:
            default_type = 'bool'
            for child in children:
                smart_types.append(default_type)

        # ln needs to change for children -------------------------------------
        if not children:
            for i in range(attr_length):
                axis = AXES[i]
                smart_lns.append(f'{ln}{axis}')
                if nn:
                    smart_nns.append(f'{nn}{axis}')
        else:
            for child in children:
                # smart_lns.append('{}{}'.format(ln, child))
                smart_lns.append(f'{child}')
                if nn:
                    # smart_nns.append('{}{}'.format(nn, child))
                    smart_nns.append(f'{child}')

        if len(smart_lns) != len(smart_types):
            LOGGER.warning('smart_lns:')
            for smart_ln in smart_lns:
                LOGGER.warning(f'{ind.nt(1)}- {smart_ln}')
            LOGGER.warning('smart_types:')
            for smart_type in smart_types:
                LOGGER.warning(f'{ind.nt(1)}- {smart_type}')
            raise RuntimeError(f'Amounts of longs names ({len(smart_lns)}) and '
                               f'rigging ({len(smart_types)}) do not match!')
        smart_dvs = _get_multi_smart_dv(dv) if dv else []
    else:
        # string attributes
        if dv is not None:
            formatted_dv = _format_dv(attr_type, dv)
            fixed_dv = get_fixed_dv(formatted_dv, min_value, max_value)
            smart_dvs.append(fixed_dv)

    # Define new attributes arguments list ------------------------------------
    attrs_args = []
    smart_parent = parent
    lock = False
    for n, (smart_type, smart_ln) in enumerate(zip(smart_types, smart_lns)):
        args = {'ln': smart_ln, 'keyable': keyable}

        if smart_nns:
            args['nn'] = smart_nns[n]

        if smart_type in (MayaAttributeType.BOOL,
                          MayaAttributeType.SHORT,
                          MayaAttributeType.SHORT2,
                          MayaAttributeType.SHORT3,
                          MayaAttributeType.LONG,
                          MayaAttributeType.LONG2,
                          MayaAttributeType.LONG3,
                          MayaAttributeType.FLOAT,
                          MayaAttributeType.FLOAT2,
                          MayaAttributeType.FLOAT3,
                          MayaAttributeType.DOUBLE,
                          MayaAttributeType.DOUBLE2,
                          MayaAttributeType.DOUBLE3,
                          MayaAttributeType.ENUM):
            args['at'] = smart_type
            if smart_parent:
                args['p'] = smart_parent

            if min_value is not None:
                args['min'] = min_value
            if max_value is not None:
                args['max'] = max_value
            if dv is not None:
                args['dv'] = get_fixed_dv(dv, min_value, max_value)

            if smart_type in MULTI_ATTRIBUTE_TYPES:
                smart_parent = smart_ln
            else:
                if len(smart_dvs):
                    # Need to ignore first smart_type which is multi
                    args['dv'] = smart_dvs[n - 1]
                if smart_type == MayaAttributeType.ENUM:
                    args['en'] = en
                    args['minValue'] = 0
                    args['maxValue'] = len(en.split(':'))
                    args['hasMinValue'] = False
                    args['hasMaxValue'] = False
        elif smart_type in (MayaAttributeType.STRING,):
            args['dt'] = smart_type
        elif smart_type in (MayaAttributeType.MULTI,):
            args['multi'] = True
            # args['dt'] = dt
        elif smart_type == 'separator':
            args['at'] = MayaAttributeType.ENUM
            args['en'] = ' '
            nice_name = get_attr_nice_name(ln)
            space = ' ' * 10
            args['nn'] = f'[{nice_name}]{space}'
            lock = True
        elif smart_type in (MayaAttributeType.COMPOUND,):
            args['at'] = MayaAttributeType.BOOL
        else:
            raise TypeError(f"Unrecognized smart_type '{smart_type}'.")
        attrs_args.append(args)

    # Create all Attributes in a row (because of maya API) and list them all --
    attr_names = _get_attr_names(item, attrs_args)

    # Check attributes and set default value and lock state -------------------
    new_attrs = []
    for attr_name in attr_names:
        new_attr = pm.PyNode(attr_name)
        new_attrs.append(new_attr)

    for new_attr in new_attrs:
        assert pm.objExists(new_attr), (f'Expected an existing new_attr named '
                                        f'{attr_name}, got: {new_attr}.')

    # Default Value -------------------------------------------------
    if smart_dvs:
        new_attrs[0].set(*smart_dvs)

    # Lock state ----------------------------------------------
    kwargs = {'lock': lock}
    for new_attr in new_attrs:
        if not pm.objExists(new_attr):
            raise RuntimeError(f'Could not create attribute {new_attr}')
        if lock:
            new_attr.set(**kwargs)
    if not new_attrs:
        raise RuntimeError('No attribute was created.')
    new_attr = new_attrs[0]
    return new_attr


def add_separator(item, name) -> Attribute:
    """Add a Separator Attribute to given item."""
    return add_attr(item, attr_type=ExtendedAttributeType.SEPARATOR, ln=name)


def _format_dv(attr_type, dv):
    """
    Return given dv value of the appropriate python type based on given maya
    attr_type and pymel mapped rigging.
    """
    LOGGER.debug(f'Formatting dv "{dv}" of type "{type(dv)}"...')
    mapped_types = {
        MayaAttributeType.BOOL        : bool,
        MayaAttributeType.SHORT       : int,
        MayaAttributeType.LONG        : int,
        MayaAttributeType.ENUM        : int,
        MayaAttributeType.DOUBLE      : float,
        MayaAttributeType.STRING      : str,
        MayaAttributeType.STRING_ARRAY: [str],
        # 'double3': Vector,
        # 'matrix': Matrix,
    }
    if attr_type not in mapped_types:
        raise RuntimeError(f"attr_type '{attr_type}' is not in mapped_types"
                           f" {list(mapped_types.keys())}")
    python_type = mapped_types.get(attr_type)
    return None if python_type is None else python_type(dv)


def _get_attr_names(item, attrs_args):
    """
    Given a list of attr_args (Maya Args), adds attributes to given item
    """
    attr_names = []
    for args in attrs_args:
        LOGGER.debug(f"{SPACE * 2}mc.addAttr('{item}', **{args})")
        if 'keyable' in args:
            keyable = args.get('keyable')
            if keyable is None:
                raise ValueError(f'Expected an int value, got: {keyable}')
        mc.addAttr(item.name(), **args)
        ln = args.get('ln')
        attr_name = f'{item}.{ln}'
        LOGGER.debug(f'{SPACE * 2}Added attr: {attr_name} '
                     f'({mc.objExists(attr_name)})')
        attr_names.append(attr_name)

    for _ in attr_names:
        LOGGER.debug(f'{SPACE}- {_}')
    return attr_names


def _get_multi_smart_dv(dv) -> list:
    """

    Args:
        dv:

    Returns:
        return a list of three times given dv if it's a float and dv otherwise.

    """
    smart_dvs = []
    if isinstance(dv, (list, tuple)):
        if len(dv) not in range(1, 4):
            raise ValueError(f'Length of default values list should be in '
                             f'range(1, 4), got: {len(dv)}.')
        # smart_dvs.append(list(dv))
        for value in dv:
            smart_dvs.append(value)
    elif isinstance(dv, (float, int)):
        smart_dvs = [dv] * 3
    return smart_dvs


def add_kwarg_attribute(dest_item, **kwargs) -> Attribute:
    """
    Function that allows creating a new dynamic attribute with same keyword
    arguments as usually maya uses but returns the newly created attribute.
    Args:
        dest_item:
        **kwargs:

    Returns:
        new pymel attribute instance.
    """
    long_name = kwargs.get(MayaAttrArg.LN.value)
    new_full_attr_name = f'{dest_item}.{long_name}'
    if pm.objExists(new_full_attr_name):
        raise AttributeNameError(f'An attribute named: '
                                 f'\'{new_full_attr_name}\' already exists.')
    pm.addAttr(dest_item, **kwargs)
    return PyNode(new_full_attr_name)
