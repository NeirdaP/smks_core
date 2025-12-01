# Standard Libraries
import traceback
from typing import Any

# Maya
from maya import cmds

# Pymel
from pymel import core as pm
from pymel.core import Attribute, PyNode
from pymel.core.nodetypes import Transform, NurbsCurve

# Core
from smks_core.src.exceptions import AttributeNameError
from smks_core.src.maya.rigging.attributes.vray import (
    get_item_vray_user_attr, get_vray_attr_value)

# Core - Utils
from smks_core.src.smks_utils.logging import Indent, LOGGER, SPACE, get_
from smks_core.src.smks_utils.maths import AXES
from smks_core.src.smks_utils.python import check_type

# Core - Maya
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.core.nodes.attributes.get.pymel import get_node_attrs
from smks_core.src.maya.rigging.average_lib import AXES
from smks_core.src.maya.rigging.matrix_switch import get_enum
from smks_core.src.maya.rigging.naming import get_reset_attr_name
from smks_core.src.maya.rigging.reset_attributes import (DV_TABLE,
                                                         store_reset_data)
from smks_core.src.maya.naming_conventions import (DEFAULT_NAMING_CONVENTION,
                                                   MayaNamingConvention)
from smks_core.src.maya.core.nodes.attributes import ExtendedAttributeType
from smks_core.src.maya.core.nodes.attributes.add import (get_multi_smart_dv,
                                                          format_dv, get_fixed_dv,
                                                          get_attr_nice_name,
                                                          get_attr_names)
from smks_core.src.maya.core.nodes.attributes.attribute_types import DoubleAttr
from smks_core.src.maya.core.nodes.attributes.connections import (
    connect_attributes)
from smks_core.src.maya.core.nodes.attributes.constants import (
    MULTI_ATTRIBUTE_TYPES, MULTI_TO_SIMPLE_TYPES)
from smks_core.src.maya.core.nodes.attributes.custom_attribute import (
    CustomAttribute)
from smks_core.src.maya.core.nodes.attributes.duplicate import (
    duplicate_attribute)
from smks_core.src.maya.core.nodes.attributes.enums import MayaAttributeType
from smks_core.src.maya.core.nodes.attributes.set.pymel import (
    set_attr_value, set_default_value)
from smks_core.src.maya.core.nodes.attributes.utils import (
    validate_model_attribute)
from smks_core.src.maya.core.nodes.dg.dg_create import dg_node
from smks_core.src.maya.core.nodes.dg import MayaDgType
from smks_core.src.maya.core.nodes.utils import (ensure_node_is_unlocked,
                                                 restore_node_lock_state)

# Core - Pymel (safe to import from low_level package)
from smks_core.src.pymel.core.virtual_instances.utils import get_pymel_item

# Local Relative Imports
from .constants import (REPORT_ATTRIBUTE_IGNORE_TYPES,
                        PM_NON_RESETABLE_ATTRIBUTE_TYPES,
                        GLOBAL_SCALE_ATTR_NAME, LINEUP_SIZE_ATTR_NAME)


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

    # apply lock state (default is False) - Fails on referenced nodes
    try:
        new_attr.set(lock=attribute.lock)
    except RuntimeError as e:
        LOGGER.warning(f'Failed to set lock state on {new_attr=}: {e}')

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

    if not dry:
        try:
            global_scale_attr = add_attr(item, attr_type=MayaAttributeType.DOUBLE,
                                         ln=GLOBAL_SCALE_ATTR_NAME,
                                         min_value=0.001, dv=1.0)
        except AttributeNameError:
            if use_existing_attributes:
                global_scale_attr = pm.PyNode(f'{item}.{GLOBAL_SCALE_ATTR_NAME}')
            else:
                raise
        try:
            lineup_size_attr = add_attr(item,
                                        attr_type=MayaAttributeType.DOUBLE,
                                        ln=LINEUP_SIZE_ATTR_NAME,
                                        min_value=0.001, dv=1.0)
        except AttributeNameError:
            if use_existing_attributes:
                lineup_size_attr = pm.PyNode(f'{item}.{LINEUP_SIZE_ATTR_NAME}')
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


def report_attribute(new_leader_node: PyNode,
                     original_attribute_holder_node: PyNode,
                     attribute_name: str, prefix: str=None,
                     force_locked: int=-1, indent: int=0) -> Attribute:
    """
    Report attribute named attribute_name from source_item onto
    destination_item
    Args:
        new_leader_node: on which new attribute should be added.
        original_attribute_holder_node: item that already holds the original
        attribute.
        attribute_name:
        prefix:
        force_locked:
        indent: logging indentation depth

    Returns:

    """
    check_type(attribute_name, str)

    if prefix is None:
        prefix = ''

    ind = Indent(indent)
    LOGGER.debug(f'{ind.nt(1)}- {attribute_name}')

    original_attribute = get_pymel_attribute_instance(
            original_attribute_holder_node, attribute_name)

    if original_attribute.type() in REPORT_ATTRIBUTE_IGNORE_TYPES:
        LOGGER.warning(f'source_attr {original_attribute} will be ignored '
                       f'because it\'s type is in '
                       f'{REPORT_ATTRIBUTE_IGNORE_TYPES}.')
        pass

    duplicated_attribute = duplicate_attribute(original_attribute,
                                               new_leader_node,
                                               prefix=prefix)

    connect_attributes(duplicated_attribute, original_attribute, force=True,
                       lock=False)

    # Make new duplicated attribute appear on the channel box as keyable
    # and unlocked
    duplicated_attribute.set(lock=False, channelBox=True)
    duplicated_attribute.set(keyable=True)
    return duplicated_attribute


def report_attributes(source_node: PyNode, destination_node: PyNode,
                      attrs: list[str], prefix=None, force_locked: int=-1):
    """
    Report Attribute.
    - duplicate attribute onto dest item
    - Copy its value
    - re-connecting it from the new dest attribute
    Args:
        source_node: source item
        destination_node: destination item
        attrs: list of attribute name
        prefix: prefix name to add before the duplicated attribute name
        force_locked: specify the locked attribute behavior (-1 for ignore,
        0 for raising errors when attributes are locked and 1 to force
        unlock and connection).

    Returns:
        List of new attributes
    """
    check_type(attrs, (list, tuple))
    return [report_attribute(source_node, destination_node, attr_name,
                             prefix=prefix, force_locked=force_locked,
                             indent=1) for attr_name in attrs]


AXES = ('X', 'Y', 'Z')
COLORS = ('R', 'G', 'B')


@undoable
def create_visibility_attribute(leader_item: str,
                                visibility_attr_model: CustomAttribute,
                                inputs: list[str]) -> str:
    """
    Args:
        leader_item: item that should hold the new visibility attribute (str)
        visibility_attr_model:
        inputs: List of attributes (str)

    Returns:

    """
    leader_attr = add_model_attribute(leader_item, visibility_attr_model)
    leader_attr_str = str(leader_attr)
    for dest_attr in inputs:
        cmds.connectAttr(leader_attr_str, dest_attr)
    return leader_attr_str


@undoable
def create_switch_attribute(master_item, attr_name, inputs,
                            add_switch_attr=True, cascade=False, labels=None,
                            dv=0):

    # check master_item input *********************************************
    master_item_msg = f"Given master item '{master_item}' doesn't exist."
    if not pm.objExists(master_item):
        LOGGER.error(master_item_msg)
        raise RuntimeError(master_item_msg)

    # check choices input *************************************************
    msg = 'Please specify at least two inputs.'
    if not inputs:
        LOGGER.error(msg)
        raise RuntimeError(msg)
    if len(inputs) < 2:
        LOGGER.error(msg)
        raise RuntimeError(msg)

    for _input in inputs:
        assert isinstance(_input, pm.Attribute), ('Expected pm.Attribute, '
                                                  f'got: {_input} of type ('
                                                  f'{type(_input)}).')

    # check attr_name input ***********************************************
    if not attr_name:
        attr_name_msg = f"Given attr_name '{attr_name}' is not valid."
        LOGGER.error(attr_name_msg)
        raise RuntimeError(attr_name_msg)
    if pm.objExists('.'.join((str(master_item), attr_name))):
        attr_exists_msg = f"Given attr_name '{attr_name}' already exists."
        LOGGER.error(attr_exists_msg)
        raise RuntimeError(attr_exists_msg)

    LOGGER.debug(f'labels: {labels}')

    # Core Script *********************************************************
    # Use label if exists
    if labels:
        if not len(labels) == len(inputs):
            labels_msg = (f'Please make sure that inputs (currently '
                          f'{len(inputs)}) and labels amounts (currently '
                          f'{len(labels)}) are identical.')
            LOGGER.error(labels_msg)
            raise RuntimeError(labels_msg)
        name_particles = list(labels)
    else:
        name_particles = list(inputs)

    LOGGER.info(f'name_particles: {name_particles}')

    index_attr = _get_switch_attr(name_particles, master_item,
                                 f'{attr_name}_index',
                                  attr_type=MayaAttributeType.SHORT, dv=dv)

    switch_attr = None
    if add_switch_attr:
        switch_attr = _get_switch_attr(name_particles, master_item,
                                      f'{attr_name}_switch',
                                       attr_type=MayaAttributeType.ENUM, dv=dv)

    cnds = []
    index = 0
    short_master_name = master_item.split('|')[-1]
    short_master_name = short_master_name.split(':')[-1]
    LOGGER.debug('Parsing inputs...')
    for name_particle, input_name in zip(name_particles, inputs):

        LOGGER.debug(f'{SPACE}- index: {index}')
        LOGGER.debug(f'{SPACE * 2}name_particle: {name_particle}')
        LOGGER.debug(f'{SPACE * 2}input_name: {input_name}')

        # Define condition node name
        cnd_name = f'{short_master_name}_{attr_name}_switch_{name_particle}_cnd'

        # Create condition node
        cnd = pm.createNode('condition', n=cnd_name)
        LOGGER.debug(f'{SPACE * 2}cnd: {cnd}')

        # Condition settings
        pm.connectAttr(index_attr, cnd.firstTerm)
        cnd.secondTerm.set(index)

        # Connect condition nodes together in cascade
        LOGGER.info(f'cnd.outColorR: {cnd.outColorR}')
        LOGGER.info(f'input_name: {input_name}')
        cnd.outColorR.connect(input_name)
        cnd.colorIfTrue.set([1, 1, 1])

        if not index:
            # Set the first condition node's colorIfFalse attribute to 0
            # pm.setAttr('{}.colorIfFalse'.format(cnd), 0, 0, 0)
            cnd.colorIfFalse.set([0, 0, 0])
        else:
            if cascade:
                pm.connectAttr(cnds[-1].outColor, cnd.colorIfFalse)
            else:
                cnd.colorIfFalse.set([0, 0, 0])

        cnds.append(cnd)
        index += 1

    if switch_attr:
        switch_attr.connect(index_attr)

    return switch_attr, index_attr


def create_unswitch_attribute(master_item, attr_name, input_name, labels=None):

    # check master_item input_name ********************************************
    master_item_msg = f"Given master item '{master_item}' doesn't exist."
    if not pm.objExists(master_item):
        LOGGER.error(master_item_msg)
        raise RuntimeError(master_item_msg)

    # check choices input_name ************************************************
    msg = 'Please specify an input_name.'
    if not input_name:
        LOGGER.error(msg)
        raise RuntimeError(msg)

    # check attr_name input_name **********************************************
    if not attr_name:
        attr_name_msg = f"Given attr_name '{attr_name}' is not valid."
        LOGGER.error(attr_name_msg)
        raise RuntimeError(attr_name_msg)
    if pm.objExists('.'.join((master_item, attr_name))):
        attr_exists_msg = (f"Given attr_name '{attr_name}' already "
                           f"exists.")
        LOGGER.error(attr_exists_msg)
        raise RuntimeError(attr_exists_msg)

    LOGGER.debug('labels: {}'.format(labels))

    # Core Script *************************************************************
    # Use label if exists
    if not labels:
        labels_msg = ('Please provide labels for each desired output attribute.'
                      f' {len(labels)}')
        LOGGER.error(labels_msg)
        raise RuntimeError(labels_msg)

    # Create switch_attr
    en = ':'.join(labels)
    switch_attr = add_attr(master_item, 'enum', f'{attr_name}_unswitch',
                           en=en, dv=None)

    cnds = []
    index = 0
    print(f'COLORS: {COLORS}')
    print(f'labels: {labels}')

    for label, color in zip(labels, COLORS):

        print(f'index: {index}')
        print(f'label: {label}')

        # Define condition node name
        cnd_name = '_'.join((master_item, attr_name, label, 'switch', 'cnd'))

        # Create condition node
        cnd = pm.createNode('condition', n=cnd_name)
        print(f'cnd: {cnd}')

        # Condition settings
        pm.connectAttr(switch_attr, cnd.firstTerm)
        # pm.setAttr('.'.join((cnd, 'secondTerm')), index)
        cnd.secondTerm.set(index)

        # Connect condition nodes together in cascade
        pm.connectAttr(input_name, f'{cnd}.colorIfTrue{color}')

        if not index:
            # Set the first condition node's colorIfFalse attribute to 0 0 0
            cnd.colorIfFalse.set(0, 0, 0)
        else:
            # Connect condition nodes together in cascade
            pm.connectAttr(cnds[-1].outColor, cnd.colorIfFalse)

        cnds.append(cnd)
        index += 1

    # Create output attr
    output_attrs = add_attr(master_item, 'double3',
                            f'{attr_name}_output', children=AXES)
    sub_attrs = list(output_attrs[1:])
    for attr, color in zip(sub_attrs, COLORS):
        pm.connectAttr(f'{cnds[-1]}.outColor{color}', attr)

    return switch_attr, output_attrs


def _get_switch_attr(name_particles: list, master_item, attr_name: str,
                     attr_type=MayaAttributeType.ENUM, dv=0):
    """Add either an enum or a short attribute to given master item."""
    args = (master_item, attr_type, attr_name)
    kwargs = {'dv': dv}
    if attr_type==MayaAttributeType.ENUM:
        str_name_particles = [_.split('|')[-1] for _ in name_particles]
        kwargs['en'] = ':'.join(str_name_particles)
    elif attr_type==MayaAttributeType.SHORT:
        kwargs['min_value'] = 0
        kwargs['max_value'] = len(name_particles) - 1
    else:
        raise TypeError(f'Unexpected attr_type: {attr_type}.')
    switch_attr = add_attr(*args, **kwargs)
    return switch_attr


def create_rotate_master_axis_switch(master_item, input_item):
    logger = LOGGER.getLogger("smks_core.rigging")
    logger.setLevel(LOGGER.INFO)

    inputs = ['{}.rotate{}'.format(input_item, i) for i in AXES]
    logger.debug('inputs: {}'.format(inputs))
    attr_name = 'master_rotation_axis'
    axis_switch_attrs = create_switch_attribute(master_item, attr_name, inputs,
                                                labels=AXES)
    return axis_switch_attrs


def create_translate_master_axis_switch(master_item, input_item):
    logger = LOGGER.getLogger("smks_core.rigging")
    logger.setLevel(LOGGER.INFO)

    inputs = ['{}.translate{}'.format(input_item, i) for i in AXES]
    logger.debug('inputs: {}'.format(inputs))
    attr_name = 'master_translate_axis'
    axis_switch_attrs = create_switch_attribute(master_item, attr_name, inputs,
                                                labels=AXES)
    return axis_switch_attrs


def add_control_attr(controller, leaders, default_leader_index, prefix=''):
    LOGGER.debug('prefix: {}'.format(prefix))

    basename = '_'.join([_f for _f in [prefix, 'matrix'] if _f])

    add_separator(controller, f'{basename}_switch')

    control_attr = add_attr(controller, attr_type='enum',
                            ln=f'{basename}_leader', en=get_enum(leaders),
                            dv=None)
    cmds.setAttr(control_attr, default_leader_index)
    return control_attr


def add_reset_data_attr(item, reset_attr_name):
    reset_data_attr = add_attr(item, MayaAttributeType.STRING,
                               ln=reset_attr_name)
    reset_data_attr.set(lock=False)
    return reset_data_attr


def get_single_attr_data(item, attr, type_exceptions=('string',)):
    full_attr_name = f'{item}.{attr}'
    full_attr = pm.PyNode(full_attr_name)
    attr_type = full_attr.get(type=True)

    tolerance = 0.00001

    if attr_type not in PM_NON_RESETABLE_ATTRIBUTE_TYPES:
        current_value = full_attr.get()

        user_defined = pm.listAttr(full_attr, m=False, v=True, k=True,
                                   shortNames=True, ud=True)
        if user_defined:
            if full_attr.type() in type_exceptions:
                raise TypeError(f'User Defined attribute {full_attr} is of '
                                f'type {full_attr.type()} and will be ignored.')
            default_value = pm.addAttr(full_attr, q=True, dv=True)
            if default_value is None:
                raise ValueError('User Defined attribute\'s Default value is '
                                 'None.')

            low_default = default_value - tolerance
            high_default = default_value + tolerance
            if not low_default < current_value < high_default:
                pm.addAttr(full_attr, e=True, dv=current_value)
                default_value = pm.addAttr(full_attr, q=True, dv=True)
        else:
            default_value = DV_TABLE.get(attr, None)
            if default_value is None:
                raise ValueError(f'Unable to get a proper default_Value for '
                                 f'attr {attr}')

            low_default = default_value - tolerance
            high_default = default_value + tolerance
            if not low_default < current_value < high_default:
                value = full_attr.get()
                return value
    raise RuntimeError(f'Unable to define reset_attr_data for {full_attr}')


def get_reset_data_dict(item, type_exceptions=('string',),
                        naming_convention=DEFAULT_NAMING_CONVENTION) -> dict:
    """
    Get Reset Attribute Data.
    Args:
        item: item to get reset_attr_data from
        type_exceptions: item rigging to ignore
        naming_convention: naming convention (default Supamonks)

    Returns:
        Every default value that is not default (0, or 1 for scale)

    """
    reset_attr_data = {}

    # get keyable attrs
    attrs = get_node_attrs(item, short_names=True)
    if not attrs:
        return reset_attr_data

    # get string store attribute
    reset_attr_name = get_reset_attr_name(naming_convention)

    # remove reset_attr_name from attrs
    if reset_attr_name in attrs:
        attrs.remove(reset_attr_name)

    # Fill reset_attr dict
    for attr in attrs:
        try:
            value = get_single_attr_data(item, attr,
                                         type_exceptions=type_exceptions)
            reset_attr_data[attr] = value
        except Exception:
            pass
    return reset_attr_data


def get_reset_data_dict_from_item(
        item: str,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION) \
        -> dict[str, Any]:
    try:
        # Get reset data dictionary
        data = get_reset_data_dict(item, naming_convention=naming_convention)
    except Exception as e:
        LOGGER.warning(str(e))
        data = {}
    return data


def store_reset_data_for_all_attributes(
        item: str,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION):
    """Store Reset Attribute Data."""
    if not pm.objExists(item):
        raise RuntimeError(f'item: {item} doesn\'t exist.')
    data = get_reset_data_dict_from_item(item,
                                         naming_convention=naming_convention)
    return store_reset_data(f'{item}', data)


def store_items_reset_attr_data(
        items: list[Transform],
        naming_convention=DEFAULT_NAMING_CONVENTION) -> list[str]:
    """

    Args:
        items: list of maya items
        naming_convention:

    Returns:
        List of potential warnings.
    """
    warnings = []
    for item in items:
        try:
            store_reset_data_for_all_attributes(f'{item}', naming_convention)
        except Exception as e:
            traceback.print_exc()
            warning = str(e)
            warnings.append(warning)

    if warnings:
        for warning in warnings:
            LOGGER.warning(warning)
        raise RuntimeError(
            f'store_items_reset_attr_data on {len(items)} items, ended with '
            f'{len(warnings)} warnings (see script editor for more details).')
    return warnings


def update_vray_attr_sub_value(item, searched_key, new_sub_value):
    vray_user_attr = get_item_vray_user_attr(item)
    LOGGER.info(f'vray_user_attr: {vray_user_attr}')

    previous_value = get_vray_attr_value(item)
    LOGGER.info(f'previous_value: {previous_value}')

    value_dict = {}
    for sub_value in previous_value.split(';'):
        LOGGER.info(f'{SPACE}- {sub_value}')
        split_parts = sub_value.split('=')
        LOGGER.info('{}split_parts: {}'.format(SPACE * 2, split_parts))
        key, value = split_parts
        if key == searched_key:
            value_dict[key] = new_sub_value
        else:
            value_dict[key] = value
    if searched_key not in list(value_dict.keys()):
        value_dict[searched_key] = new_sub_value

    new_parts = []
    for key, value in value_dict.items():
        new_parts.append('{}={}'.format(key, value))
    LOGGER.info('new_parts: {}'.format(new_parts))

    new_value = ';'.join(new_parts)
    LOGGER.info('new_value: {}'.format(new_value))
    if previous_value == new_value:
        LOGGER.warning('previous and new values are identical!')

    LOGGER.info('Updating vray_user_attr \'{}\' with new_value: {}'.format(
        vray_user_attr, new_value))
    update_attr(vray_user_attr, new_value)


def set_enum_dv(full_attr: str, search: str):
    """
    Look for search in given enum values and set it as the default value.
    Args:
        full_attr:
        search:

    Returns:
        Newly set default value.

    Raises:
        AssertionError: if the search str can be found in more than one
        of the enum values.

    """
    attr = pm.PyNode(full_attr)
    LOGGER.info(f'attr: {attr}')
    LOGGER.info(f'search: {search}')

    enum = pm.getEnums(attr)
    LOGGER.info(f'enum: {enum}')
    valid_keys = [key for key in enum.keys() if search in key.lower()]
    assert len(valid_keys) == 1, (f'Expected exactly one valid key, got: '
                                  f'{valid_keys}')
    valid_key = valid_keys[0]
    LOGGER.info(f'{get_(1)}valid_key: {valid_key}')
    attr.set(valid_key)
    dv = enum.get(valid_key)
    LOGGER.info(f'{get_(1)}dv: {dv}')
    set_default_value(attr, dv)
    LOGGER.info('')
    return dv
