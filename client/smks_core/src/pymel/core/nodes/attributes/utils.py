# Standard Libraries

# Pymel
from pymel import core as pm
from pymel.core import Attribute
from pymel.core.nodetypes import Transform, NurbsCurve

# Core
from smks_core.src.exceptions import AttributeNameError

# Core - Utils
from smks_core.src.smks_utils.logging import Indent, LOGGER, SPACE
from smks_core.src.smks_utils.maths import AXES
from smks_core.src.smks_utils.python import check_type

# Core - Maya
from smks_core.src.maya.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.src.maya.nodes.attributes import ExtendedAttributeType
from smks_core.src.maya.nodes.attributes.add import (get_multi_smart_dv,
                                                     format_dv, get_fixed_dv,
                                                     get_attr_nice_name,
                                                     get_attr_names)
from smks_core.src.maya.nodes.attributes.attribute_types import DoubleAttr
from smks_core.src.maya.nodes.attributes.constants import (
    MULTI_ATTRIBUTE_TYPES, MULTI_TO_SIMPLE_TYPES)
from smks_core.src.maya.nodes.attributes.custom_attribute import (
    CustomAttribute)
from smks_core.src.maya.nodes.attributes.enums import MayaAttributeType
from smks_core.src.maya.nodes.attributes.set.pymel import set_attr_value
from smks_core.src.maya.nodes.attributes.utils import validate_model_attribute
from smks_core.src.maya.nodes.dg.dg_create import dg_node
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.maya.nodes.utils import (ensure_node_is_unlocked,
                                            restore_node_lock_state)

# Core - Pymel (safe to import from low_level package)
from smks_core.src.pymel.core.virtual_instances.get import get_pymel_item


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
        smart_dvs = get_multi_smart_dv(dv) if dv else []
    else:
        # string attributes
        if dv is not None:
            formatted_dv = format_dv(attr_type, dv)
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
    attr_names = get_attr_names(item, attrs_args)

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


def add_model_attribute(item_name: str,
                        attribute: CustomAttribute) -> Attribute:
    """
    Add a new attribute to item and set its default value.
    Args:
        item_name:
        attribute:

    Returns:
        newly created Pymel attribute.
    """
    check_type(item_name, str)
    validate_model_attribute(attribute)
    lock_state = ensure_node_is_unlocked(item_name)
    attr_type = attribute.attribute_type
    assert attr_type, f'Expected an attr_type, got: {attr_type}.'
    attr_name = str(attribute)
    kwargs = attribute.get_kwargs()
    channel_box = attribute.channel_box
    keyable = kwargs.get('keyable')
    pymel_item = pm.PyNode(item_name)
    new_attr = add_attr(pymel_item, attr_type, attr_name, **kwargs)

    # apply lock state (default is False)
    new_attr.set(lock=attribute.lock)

    if channel_box and not keyable:
        new_attr.set(e=True, channelBox=attribute.channel_box)
    elif channel_box and keyable:
        pm.setAttr(new_attr, k=True)

    restore_node_lock_state(item_name, lock_state)

    return new_attr


def update_attr(full_attr, value, replace=True):
    """
    Update Attr.

    Check if given attr exists and creates it if not, and then sets it's value
    to given value.
    """
    LOGGER.debug(f'full_attr: {full_attr}')

    if not pm.objExists(full_attr):
        LOGGER.debug(f'{SPACE}Creating attr...')
        item, attr_name = full_attr.split('.')
        item = get_pymel_item(item)

        value_type = type(value)
        if value_type is str:
            attr = add_attr(item, 'string', attr_name)
            if not replace:
                value = ';'.join([full_attr.get(), value])
        elif value_type is float:
            attr = add_attr(item, 'double', attr_name)
        else:
            raise TypeError(f"Unable to guess attribute type from value_type "
                            f"'{value_type}'.")
    else:
        # attr = full_attr
        attr = full_attr
    attr = pm.Attribute(full_attr)
    LOGGER.debug(f'attr: {attr}')
    LOGGER.debug(f'attr_type: {attr.type()}')

    # Update
    LOGGER.debug(f"{SPACE}Setting value '{value}'...")
    if replace:
        new_value = set_attr_value(attr, value)
    LOGGER.debug(f"{SPACE}new_value: {new_value}")


def get_auto_orient_weight_attr(attr_holder, ln, dv=0):
    attr_model = DoubleAttr(f'{ln}_auto_orient', min_value=0, max_value=1,
                            dv=dv, keyable=True)
    blend_attr = add_model_attribute(f'{attr_holder}', attr_model)
    return blend_attr


def add_grouped_attrs(base_item, attrs_hierarchy_dict: dict,
                      search_replace: dict):
    """Add Grouped Attrs."""
    attrs = []
    separators = []
    for attr_name, children_dict in attrs_hierarchy_dict.items():
        if children_dict:
            nice_name = str(attr_name)
            for search, replace in search_replace.items():
                nice_name = attr_name.replace(search, replace)
            separators.append(add_attr(base_item, 'separator',
                                       attr_name, nn=nice_name))
            add_grouped_attrs(base_item, children_dict,
                              search_replace=search_replace)
        else:
            attrs.append(add_attr(base_item, 'double', attr_name,
                                  min_value=0, max_value=10))
    return attrs


def add_shape_scale_factor_attribute(shape: NurbsCurve) -> Attribute:
    """
    Add a scale_factor attribute on given shape that will multiply the
    coordinates of every shape points
    Args:
        shape: nurbsCurve shape to be multiplied

    Returns:
        new shape_factor attribute
    """
    attr = 'scale'
    children_attrs = [f'{attr}{axis.upper()}' for axis in AXES]
    scale_factor_attr = add_attr(shape, MayaAttributeType.DOUBLE3, attr,
                                 children=children_attrs, dv=1)
    all_points = [point.get() for point in shape.controlPoints]
    for i, point in enumerate(shape.controlPoints):
        point_coordinates = all_points[i]
        all_points.append(point_coordinates)
        md = dg_node(MayaDgType.MULTIPLY_DIVIDE,f'{shape}_pt{i}_scale_md')
        md.input1.set(point_coordinates)
        pm.connectAttr(scale_factor_attr, md.input2)
        pm.connectAttr(md.output, point)
    return scale_factor_attr


def add_scale_attributes(item, use_existing_attributes=False,
                         naming_convention=DEFAULT_NAMING_CONVENTION,
                         dry: bool=False):
    """
    Add two custom attributes to drive the X,Y and Z Scale value of given item
    such as:
    ScaleX = global_scale_attr * lineup_size_attr
    ScaleY = global_scale_attr * lineup_size_attr
    ScaleZ = global_scale_attr * lineup_size_attr
    """
    global_scale_attr_name = 'globalScale'
    lineup_size_attr_name = 'lineupSize'
    if not dry:
        try:
            global_scale_attr = add_attr(item, attr_type=MayaAttributeType.DOUBLE,
                                         ln=global_scale_attr_name,
                                         min_value=0.001, dv=1.0)
        except AttributeNameError:
            if use_existing_attributes:
                global_scale_attr = pm.PyNode(f'{item}.{global_scale_attr_name}')
            else:
                raise
        try:
            lineup_size_attr = add_attr(item,
                                        attr_type=MayaAttributeType.DOUBLE,
                                        ln=lineup_size_attr_name,
                                        min_value=0.001, dv=1.0)
        except AttributeNameError:
            if use_existing_attributes:
                lineup_size_attr = pm.PyNode(f'{item}.{lineup_size_attr_name}')
            else:
                raise

    name = naming_convention.get_name(core_name='global_lineup',
                                      item_type=MayaDgType.MULT_DOUBLE_LINEAR,
                                      side=None)
    if dry:
        return name

    global_lineup_mdl = pm.createNode(MayaDgType.MULT_DOUBLE_LINEAR.value,
                                      n=name)

    pm.connectAttr(global_scale_attr, global_lineup_mdl.input1)
    pm.connectAttr(lineup_size_attr, global_lineup_mdl.input2)

    pm.setAttr(item.scale, lock=False)
    pm.connectAttr(global_lineup_mdl.output, item.scaleX)
    pm.connectAttr(global_lineup_mdl.output, item.scaleY)
    pm.connectAttr(global_lineup_mdl.output, item.scaleZ)
    pm.setAttr(item.scale, lock=True)
    lineup_size_attr.set(lock=True)


def get_pymel_attribute_instance(node, attribute_name: str) -> pm.Attribute:
    """

    Args:
        node: maya node
        attribute_name: attribute name

    Returns:
        Attribute instance.

    """
    return pm.PyNode(f'{node}.{attribute_name}')
