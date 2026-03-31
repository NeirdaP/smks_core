# Standard Libraries
import random
import traceback
from typing import Any

# Maya
from maya import cmds

# Pymel
from pymel import core as pm
from pymel.core import Attribute, PyNode
from pymel.core.nodetypes import Transform, NurbsCurve, Shape, MultiplyDivide

# Core
from smks_core.src.exceptions import (AttributeNameError,
                                      MissingResetAttributeError)
from smks_core.src.maya.animation import ANIM_CURVE_TYPES
from smks_core.src.maya.core.nodes.attributes.connection_utils import (
    connect_attributes)
from smks_core.src.maya.core.nodes.attributes.reset_utils import (
    get_stored_reset_attr_data, get_reset_value_bis)
from smks_core.src.maya.core.nodes.attributes.validator_utils import (
    check_input_attrs, validate_attribute)
from smks_core.src.maya.core.nodes.builder_utils import create_node

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER, SPACE, get_, slog
from smks_core.src.smks_utils.maths import AXES

# Core - Maya
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.core.nodes.attributes.constants import (
    MULTI_ATTRIBUTE_TYPES, FORBIDDEN_ATTRIBUTE_TYPES, FORBIDDEN_DATA_TYPES)
from smks_core.src.maya.core.nodes.attributes.lock_utils import (
    ensure_attribute_is_unlocked, restore_attribute_lock_state)
from smks_core.src.maya.core.nodes.average_utils import AXES
from smks_core.src.maya.rigging.matrix_switch import get_enum
from smks_core.src.maya.rigging.naming import get_reset_attr_name
from smks_core.src.maya.rigging.reset_attributes import (DV_TABLE,
                                                         store_reset_data)
from smks_core.src.maya.naming_conventions import (DEFAULT_NAMING_CONVENTION,
                                                   MayaNamingConvention)
from smks_core.src.maya.core.nodes.attributes import CustomMayaAttributeType

from smks_core.src.maya.core.nodes.attributes.utils import (
    add_model_attribute as add_model_attribute_cmds, set_attribute)
from smks_core.src.maya.core.nodes.attributes.new_attribute_settings_utils import \
    normalize_attribute

from smks_core.src.maya.core.nodes.attributes.attribute_types import DoubleAttr
from smks_core.src.maya.core.nodes.attributes.new_attribute_settings import (
    NewAttributeSettings)
from smks_core.src.maya.core.nodes.attributes.enums import (MayaAttributeType,
                                                            MayaAttrArg,
                                                            AttributeType)

from smks_core.src.maya.core.nodes.dg.dg_create import dg_node
from smks_core.src.maya.core.nodes.dg import MayaDgType

from smks_core.src.maya.core.nodes.attributes.add import (add_attr as
                                                          add_attr_cmds)
from smks_core.src.maya.rigging.attributes.vray import (
    get_item_vray_user_attr, get_vray_attr_value)

# Core - Pymel (safe to import from low_level package)
from smks_core.src.pymel.core.virtual_instances.utils import get_pymel_item
from smks_core.src.smks_utils.python import ensure_lists_cardinality
from smks_core.src.smks_utils.python.lists import compare_attribute_lists

# Local Relative Imports
from .constants import (PM_NON_RESETABLE_ATTRIBUTE_TYPES,
                        GLOBAL_SCALE_ATTR_NAME, LINEUP_SIZE_ATTR_NAME)


def add_attr(maya_node: [str, Transform],
             attr_type: AttributeType,
             ln: str,
             nn: str=None,
             en: str=None,
             min_value: float=None,
             max_value: float=None,
             dv: float=None,
             parent: Attribute=None,
             children: list=None,
             channel_box: bool=True,
             keyable: bool=True,
             multi: bool=False,
             lock: bool=False) -> Attribute:
    """
    Add a new Maya custom attr to given item.
    Args:
        maya_node: maya item
        attr_type: maya attribute type
        ln: long name of the new attribute
        nn: nice name of the new attribute (optional)
        en: enum sequence string (using ':' separators)
        min_value: minimum value (optional)
        max_value: maximum value (optional)
        dv: default value (optional)
        parent: parent attribute
        children: list of children attributes
        channel_box:
        keyable: make attribute keyable
        multi:
        lock:

    Returns:
        New custom attribute

    Raises:
        NameError: if item already has an attribute named ln
        NameError: if given ln argument is empty
        TypeError: if given ln argument is not of string_types
    """
    main_attr = add_attr_cmds(str(maya_node), attr_type, ln,
                              nn=nn,
                              en=en,
                              min_value=min_value,
                              max_value=max_value,
                              dv=dv,
                              parent=parent,
                              children=children,
                              channel_box=channel_box,
                              keyable=keyable,
                              multi=multi,
                              lock=lock)
    return pm.Attribute(main_attr)  # return Pymel Attribute instances


def add_separator(item, name) -> Attribute:
    """Add a Separator Attribute to given item."""
    return add_attr(item, attr_type=CustomMayaAttributeType.SEPARATOR, ln=name)


def add_model_attribute(maya_node: str,
                        attribute: NewAttributeSettings) -> Attribute:
    """
    Pymel wrapper for maya.core.nodes.attributes.utils.add_model_attribute cmds
    Args:
        maya_node:
        attribute:

    Returns:
        newly created Pymel attribute.
    """
    new_attr = add_model_attribute_cmds(maya_node, attribute)
    return pm.Attribute(new_attr)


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


def get_auto_orient_weight_attr(attr_holder, ln: str, dv=0):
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
        name = f'{shape}_pt{i}_scale_md'
        md = dg_node(MayaDgType.MULTIPLY_DIVIDE,name)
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

    name = naming_convention.compute_name(core_name='global_lineup',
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


def get_pymel_attribute_instance(
        node: str | PyNode,
        attribute_name: str | NewAttributeSettings) -> Attribute:
    """

    Args:
        node: maya node
        attribute_name: attribute name

    Returns:
        Attribute instance.

    """
    attribute_name = normalize_attribute(attribute_name)
    return Attribute(f'{node}.{attribute_name}')


AXES = ('X', 'Y', 'Z')
COLORS = ('R', 'G', 'B')


@undoable
def create_visibility_attribute(leader_item: str,
                                visibility_attr_model: NewAttributeSettings,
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


def connect_attributes(source_attribute: str | Attribute,
                       destination_attribute: str | Attribute,
                       force: bool=True, lock: bool=False):
    """
    Connect source_attribute to destination_attribute
    Args:
        source_attribute:
        destination_attribute:
        force: Forces the connection. If the destination is already connected,
        the old connection is broken and the new one made.
        lock: If the argument is true, the destination attribute is locked
        after making the connection. If the argument is false, the connection
        is unlocked before making the connection.

    Returns:

    """
    if not isinstance(source_attribute, Attribute):
        source_attribute = pm.PyNode(source_attribute)
        if not isinstance(source_attribute, Attribute):
            raise TypeError(f'Expected a Maya attribute, got: '
                            f'{source_attribute}')

    if not isinstance(destination_attribute, Attribute):
        destination_attribute = pm.PyNode(destination_attribute)
        if not isinstance(destination_attribute, Attribute):
            raise TypeError(f'Expected a Maya attribute, got: '
                            f'{destination_attribute}')

    dest_attr_str = str(destination_attribute)
    dest_lock_state = ensure_attribute_is_unlocked(dest_attr_str)
    if dest_lock_state:
        LOGGER.info(f'Unlocking destination_attribute: {dest_attr_str} for '
                    'connection...')
        destination_attribute.set(lock=False)

    # source_attribute.set(lock=False)  # TODO - is it necessary?

    LOGGER.info(f'Connecting {source_attribute} -> {destination_attribute} ('
                f'force={force}, lock={lock})')
    source_split_attr = split_attr(source_attribute)
    dest_split_attr = split_attr(destination_attribute)
    if len(source_split_attr) != len(dest_split_attr):
        raise IndexError('Different amounts of elementary attrs have been '
                         f'found for source ({source_attribute}) and '
                         f'destination ({destination_attribute}) attrs!')
    for src_at, dest_at in zip(source_split_attr, dest_split_attr):
        pm.connectAttr(src_at, dest_at, force=force)
    restore_attribute_lock_state(dest_attr_str, dest_lock_state)


def split_attr(attr):
    """
    Split Attr.

    Return a list containing single children attributes from any given
    attr example: xxx.rotate --> [xxx.rotateX, xxx.rotateY, xxx.rotateZ].
    """
    LOGGER.debug(f'attr: {attr}')

    elementary_attrs = []
    object_name = attr.split('.')[0]
    attr_type = pm.getAttr(attr, type=True)
    if attr_type in MULTI_ATTRIBUTE_TYPES:
        children_attrs = pm.listAttr(attr, c=True)[1:]
        # LOGGER.debug('children_attrs:')
        for c_attr in children_attrs:
            # LOGGER.debug('    - {}'.format(c_attr))
            e_attr = f'{object_name}.{c_attr}'
            # LOGGER.debug('e_attr: {}'.format(e_attr))
            elementary_attrs.append(e_attr)
    else:
        elementary_attrs.append(attr)
    LOGGER.debug('elementary_attrs:')
    for e_attr in elementary_attrs:
        LOGGER.debug('    - {}'.format(e_attr))
    return elementary_attrs


def connect_attribute(source_attr, dest_attr, force=False):
    """Connect Attribute."""
    LOGGER.debug(f"Connecting '{source_attr}' -> '{dest_attr}'")
    source_split_attr = split_attr(source_attr)
    dest_split_attr = split_attr(dest_attr)
    if len(source_split_attr) != len(dest_split_attr):
        raise IndexError('Different amounts of elementary attrs have been '
                         f'found for source ({source_attr}) and destination '
                         f'({dest_attr}) attrs!')
    for src_at, dest_at in zip(source_split_attr, dest_split_attr):
        pm.connectAttr(src_at, dest_at, force=force)


def get_in_mesh_attr(source_shape: Shape) -> Attribute:
    """
    Return item's inMesh attribute
    Raise an error if given item has more than one shape
    Args:
        source_shape:

    Returns:
        source_shape's inMesh attribute
    """
    return source_shape.inMesh


def get_out_mesh_attr(source_shape: Shape):
    """

    Args:
        source_shape:

    Returns:
        source_shape's outMesh attribute
    Raises:
        Exception: if given item has more than one shape
    """
    # item_transform = pymel.get_pymel_item(item_transform)
    # source_shape = shapes.get_shape(item_transform)
    return source_shape.outMesh


def get_add_attr_arg_setting(
        attr, attr_arg: MayaAttrArg, prefix: str=None,
        forbidden_attribute_types=FORBIDDEN_ATTRIBUTE_TYPES,
        forbidden_data_types=FORBIDDEN_DATA_TYPES) -> Any | None:
    str_arg = attr_arg.value
    q_kwargs = {str_arg: True}
    try:
        value = pm.attributeQuery(attr.attrName(), n=attr.node(), **q_kwargs)
    except TypeError as e:
        q_kwargs['query'] = True
        try:
            value = pm.addAttr(str(attr), **q_kwargs)
        except TypeError as e2:
            value = cmds.addAttr(str(attr), **q_kwargs)

    # value overrides
    if attr_arg is MayaAttrArg.PARENT:
        try:
            value_name = value.attrName(includeNode=True)
            attr_name = attr.attrName(includeNode=True)
            value = None
        except Exception as e:
            LOGGER.error(str(e))
    elif attr_arg in (MayaAttrArg.LN, MayaAttrArg.LONG_NAME) and prefix:
        value = f'{prefix}_{value}'
    elif attr_arg in (MayaAttrArg.AT, MayaAttrArg.ATTRIBUTE_TYPE):
        if value in forbidden_attribute_types:
            value = None
    elif attr_arg in (MayaAttrArg.DT, MayaAttrArg.DATA_TYPE):
        if value in forbidden_data_types:
            value = None
    return value


@undoable
def transfer_node_out_connections(old_node, new_node, suffix='_bs'):
    outcoming_connections = get_outcoming_connections(old_node)

    LOGGER.info('outcoming_connections:')
    for start, end in outcoming_connections:
        LOGGER.info(f'{SPACE}- {start} ({type(start)}) -> {end} ({type(end)})')
        node = start.node()
        LOGGER.info('node: {} (type: {})'.format(node, type(node)))
        if node.name() != old_node.name():
            raise NameError(
                'node.name() {} != old_node.name() {}'.format(node, old_node))
        attr_name = start.attrName()
        new_start = pm.PyNode(f'{new_node}.{attr_name}{suffix}')
        LOGGER.info(f'{SPACE * 2}Connecting ({start}) - {new_start} -> {end}')
        try:
            pm.connectAttr(new_start, end, f=True)

        except Exception as e:
            print(e)


def get_incoming_connections(node):
    """
    :return: list of tuples of each connected couple (source, dest)
    :rtype: list
    """
    incoming_connections = pm.listConnections(node, p=True, s=True, d=False)
    connection_table = []
    for start_plug in incoming_connections:
        # Reading where connectio ends
        end_plug = pm.listConnections(start_plug, p=True, s=False, d=True)[0]
        end_plug = get_alias_attr(end_plug)
        start_plug = get_alias_attr(start_plug)
        connection_table.append((start_plug, end_plug))
    return connection_table


@undoable
def connect_meshes(source_msh, dest_msh):
    source_attr = get_out_mesh_attr(source_msh)
    dest_attr = get_in_mesh_attr(dest_msh)
    LOGGER.debug(f'Connecting {source_attr} -> {dest_attr}')
    pm.connectAttr(source_attr, dest_attr)


def get_in_msh(item, i=0):
    in_msh_attr = get_in_mesh_attr(item)
    slog(f'Listing {in_msh_attr} connections...')
    connections = pm.listConnections(
        in_msh_attr, p=False, s=True, d=False, skipConversionNodes=True)
    for connection in connections:
        slog(connection, o=1, i=i)
    return connections


def unlocked_connect_attr(source_attr: Attribute, destination_attr: Attribute):
    """
    Unlock given source and destination attributes, if locked, connect them,
    and then lock them again (if locked in the first place).
    Args:
        source_attr: attribute that should be the source of the new
        connection.
        destination_attr: attribute that should receive the new connection

    Returns:

    """
    attrs = []
    for attr in (source_attr, destination_attr):
        if isinstance(attr, str):
            attrs.append(pm.PyNode(attr))
        elif isinstance(attr, pm.Attribute):
            attrs.append(attr)
        else:
            raise TypeError(f'Expected either a str or a pm.Attribute, '
                            f'got {attr} (type: {type(attr)}).')
    locks = []
    for attr in attrs:
        locks.append(attr.get(lock=True))
        attr.set(lock=False)
    pm.connectAttr(*attrs)
    for attr, lock in zip(attrs, locks):
        attr.set(lock=lock)


def get_outcoming_connections(node):
    """
    :return: list of tuples of each connected couple (source, dest)
    :rtype: list
    """
    outcoming_connections = pm.listConnections(node, p=True, s=False, d=True)
    connection_table = []
    for start_plug in outcoming_connections:
        # Reading where connectio ends
        end_plug = pm.listConnections(start_plug, p=True, s=True, d=False)[0]
        start_plug = get_alias_attr(start_plug)
        end_plug = get_alias_attr(end_plug)
        connection_table.append((start_plug, end_plug))
    LOGGER.info('outcoming_connections:')
    for start, end in connection_table:
        LOGGER.info('{}- {} ({}) -> {} ({})'.format(
            SPACE, start, type(start), end, type(end)))
    return connection_table


def get_blend_matrix_attr(transform_a: str, transform_b: str,
                          core_name: str) -> str:
    """
    Args:
        transform_a:
        transform_b:
        core_name:

    Returns:

    """
    bm = create_node(MayaDgType.BLEND_MATRIX, core_name)
    set_attribute(bm, "envelope", 0.5)  # set to average
    connect_attributes(f"{transform_a}.worldMatrix[0]", f"{bm}.inputMatrix")
    connect_attributes(f"{transform_b}.worldMatrix[0]",
                       f"{bm}.target[0].targetMatrix")
    return f"{bm}.outputMatrix"


def get_input_connections(attribute: str | Attribute):
    """
    Args:
        attribute: attribute to get inputs from

    Returns:
         List of input connections
    """
    return pm.listConnections(attribute, p=True, s=True, d=False)


def get_output_connections(attribute: str | Attribute):
    """
    Args:
        attribute: attribute to get outputs from

    Returns:
        List of output connections
    """
    return pm.listConnections(attribute, p=True, s=False, d=True)


@undoable
def break_connections(attr, source=True, destination=False, silent=False):
    """Break connections for specified attribute."""
    connections = pm.listConnections(attr, p=True, source=source,
                                     destination=destination)
    # stored_value = pm.getAttr(attr)
    if not connections:
        if not silent:
            LOGGER.warning('No connection found.')
        return
    for connection in connections:
        pm.disconnectAttr(connection, attr)
        connection_type = pm.objectType(connection)
        if connection_type == 'animCurveTL':
            pm.delete(connection.split('.')[0])


def disconnect_attribute_lists(source_attrs: list[Attribute],
                               dest_attrs: list[Attribute]):
    """Connect attributes."""
    check_input_attrs(source_attrs, dest_attrs)
    [disconnect_attr(s, d) for s, d in zip(source_attrs, dest_attrs)]


def disconnect_attr(source_attr, dest_attr):
    """
    Disconnect given source_attr from dest_attr.
    """
    pm.disconnectAttr(source_attr, dest_attr)


def connect_attribute_lists(source_attrs: list[Attribute],
                            dest_attrs: list[Attribute], force=False):
    """Connect attributes."""
    # check_input_attrs(source_attrs, dest_attrs)
    ensure_lists_cardinality(source_attrs, dest_attrs)
    [connect_attributes(s, d, force=force) for s, d in zip(source_attrs,
                                                           dest_attrs)]


def duplicate_am_attrs(source_item, destination_item):
    copy_attributes(source_item, destination_item, copy_value=True)
    return True


def transfer_connection(previous_attr, new_attr):
    previous_attr.set(lock=False)
    input_connections = get_input_connections(previous_attr)
    for input_connection in input_connections:
        pm.connectAttr(input_connection, new_attr)
    break_connections(previous_attr)


def rig_aim_micro(connected_joint, center_item, up_item, base_name):
    LOGGER.info('Rigging connected_joint: {}.'.format(connected_joint))
    channels = 'tr'
    axes = 'xyz'
    connected_null = connected_joint.getParent()

    center_loc = pm.spaceLocator(n='{}_center_loc'.format(connected_joint))
    center_pos = pm.xform(center_item, q=True, ws=True, t=True)
    pm.xform(center_loc, ws=True, t=center_pos)

    matrix = pm.xform(connected_joint, q=True, ws=True, matrix=True)
    aim_loc = pm.spaceLocator(n='{}_aim_loc'.format(base_name))
    aim_null = pm.createNode('transform', n='{}_aim_null'.format(base_name))
    pm.parent(aim_loc, aim_null)
    pm.xform(aim_null, ws=True, matrix=matrix)

    for channel in channels:
        parent_attr = pm.Attribute('{}.{}'.format(connected_joint, channel))
        aim_loc_p_attr = pm.Attribute('{}.{}'.format(aim_loc, channel))
        transfer_connection(parent_attr, aim_loc_p_attr)

        for axis in axes:
            attr = pm.Attribute(
                '{}.{}{}'.format(connected_joint, channel, axis))
            aim_loc_attr = pm.Attribute(
                '{}.{}{}'.format(aim_loc, channel, axis))
            transfer_connection(attr, aim_loc_attr)

    pm.aimConstraint(aim_loc, center_loc, aimVector=(1, 0, 0),
                     upVector=(0, 1, 0), worldUpObject=up_item)
    pm.parent(connected_null, center_loc)


@undoable
def reset_item_attrs(item, attr_exceptions=(), type_exceptions=('string',)):
    """Reset given item's attributes."""

    # type_exceptions = ('string',)
    attr_exceptions = list(attr_exceptions)
    kwargs = {'short_names': True, 'unlocked': True}

    all_attrs = get_node_attrs(item, **kwargs)
    amount = len(all_attrs)

    kwargs['user_defined'] = True
    user_attrs = get_node_attrs(item, **kwargs)

    try:
        reset_attr_data = get_stored_reset_attr_data(item)
        if reset_attr_data is None:
            reset_attr_data = {}
    except MissingResetAttributeError as e:
        LOGGER.warning(f'Unable to get stored_reset_attr_data: {e}')
        reset_attr_data = {}

    # Adding exceptions for visibility
    for _ in ('v', 'visibility'):
        if _ not in attr_exceptions:
            attr_exceptions.append(_)

    # List user attributes
    user_attributes = pm.listAttr(item, k=True, ud=True)

    reset = []
    skipped = []
    for i, attr in enumerate(all_attrs):
        try:
            full_attr_name = f'{item}.{attr}'
            full_attr = pm.PyNode(full_attr_name)
            # Check if type is in type exceptions
            if full_attr.type() in type_exceptions:
                raise TypeError(f'{attr} is of a type_exception '
                                f'({full_attr.type()}).')

            # check if attr is in attr_exceptions
            elif attr in attr_exceptions:
                raise AttributeError(f'{attr} is an attr_exception.')
            else:
                # get reset value
                reset_value = get_reset_value_bis(
                    full_attr,
                    reset_attr_data,
                    is_user_defined=attr in user_attributes,
                    type_exceptions=type_exceptions)

                validate_attribute(full_attr_name)

                # connections = pm.listConnections(full_attr)
                connections = get_incoming_connections(full_attr)
                if connections:
                    for source_plug, dest_plug in connections:
                        source_type = source_plug.node().type()
                        if source_type not in ANIM_CURVE_TYPES:
                            raise RuntimeError(
                                f'{attr} is connected to a node of type '
                                f'{source_type}. Only Animation Curve '
                                f'connections are allowed.')

            full_attr.set(reset_value)
            pm.setKeyframe(item, attribute=attr, t=[pm.currentTime(),
                                                    pm.currentTime()])
            reset.append(attr)
        except Exception as e:
            LOGGER.warning(f'Skipping attr {attr} because: {e}')
            skipped.append(attr)

    if reset:
        LOGGER.info(f'Successfully reset {len(reset)}/{amount} attributes.')

    if skipped:
        LOGGER.info(f'Skipped {len(skipped)}/{amount} attributes:')
        for skipped_attr in skipped:
            LOGGER.info(f'{get_(1)}- {skipped_attr}')
    return True


def get_node_attrs(node: str | PyNode, ignore_parents_for_multi=False,
                   short_names=False, unlocked=False,
                   user_defined=False) -> list[str]:
    """
    Get Item Attrs.

    Returns a list of given item's attributes
    Note: if optional 'ignore_parents_for_multi' argument is set to True,
    the returned list will never contain the multi attributes parent name
    (only it's children).
    """
    if not pm.objExists(node):
        raise NameError(f"given item '{node}' doesn't exist")
    raw_item_attrs = pm.listAttr(node,
                                 keyable=True,
                                 multi=False,
                                 shortNames=short_names,
                                 unlocked=unlocked,
                                 userDefined=user_defined,
                                 visible=True)
    if not raw_item_attrs:
        return []
    item_attrs = []
    if ignore_parents_for_multi:
        for raw_item_attr in raw_item_attrs:
            full_name = f'{node}.{raw_item_attr}'
            parent_attr = pm.addAttr(full_name, q=True, parent=True)
            if raw_item_attr != parent_attr:
                item_attrs.append(raw_item_attr)
    else:
        item_attrs = list(raw_item_attrs)
    return item_attrs


def get_default_value(attribute, new_value) -> Any:
    """Set Default Value."""
    if not pm.objExists(attribute):
        raise NameError(f"attribute '{attribute}' does not exist.")
    return pm.addAttr(attribute, q=True, dv=new_value)


def get_alias_attr(attribute):
    """
    Args:
        attribute:

    Returns:
        the alias attribute if exists or return attribute itself
    """
    node = attribute.node()
    alias = pm.aliasAttr(attribute, q=True)
    alias_attr = attribute
    if alias:
        alias_attr = Attribute(f'{node}.{alias}')
    return alias_attr


def set_attr_value(attr, value):
    settings = {}
    LOGGER.debug(f'Getting attr \'{attr}\' type...')
    attr_type = pm.getAttr(attr, type=True)
    LOGGER.debug(f'{SPACE}attr_type: \'{attr_type}\'')
    if attr_type == 'string':
        LOGGER.debug(f'{SPACE * 2}Type string detected!')
        settings['type'] = 'string'
    LOGGER.debug(f'Setting value: {value}...')
    pm.setAttr(attr, value, **settings)
    return pm.getAttr(attr)


def set_default_value(attribute, new_value):
    """Set Default Value."""
    if not pm.objExists(attribute):
        raise NameError(f"attribute '{attribute}' doesn't exist.")
    pm.addAttr(attribute, e=True, dv=new_value)
    return True


def randomize_selection(tx=None, ty=None, tz=None, rx=None, ry=None, rz=None,
                        sx=None, sy=None, sz=None):
    """
    Randomize Selection.

    Function that applies random values on queried transform attributes
    All are off by default.
    """
    items = pm.ls(sl=True, type='transform')
    pm.select(clear=True)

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

        print(f"Applying translates {translates} to item {item}")
        print(f"Applying rotates {rotates} to item {item}")
        print(f"Applying scales {scales} to item {item}")

        pm.xform(item, ws=True, t=translates)
        pm.xform(item, ws=True, ro=rotates)
        pm.xform(item, ws=True, s=scales)


def show_item_joint_orient(item, keyable=True):
    """Show item joint orient."""
    for axis in 'xyz':
        pm.setAttr('{}.jo{}'.format(item, axis), k=keyable)


@undoable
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
        pm.setAttr(f'{item}.rotateOrder', lock=False, cb=True, k=False)


def set_dest_attr_from_source(source_attr, dest_attr, force=False):
    """
    Set dest_attr's value with source_attr's value without connecting them.
    """
    value = pm.getAttr(source_attr)
    locked = pm.getAttr(dest_attr, lock=True)
    if locked and force:
        if force:
            pm.setAttr(dest_attr, lock=False)
            pm.setAttr(dest_attr, value)
            pm.setAttr(dest_attr, lock=True)
    if not locked:
        pm.setAttr(dest_attr, value)


def set_dest_attrs_from_source_attrs(source_attrs: list[Attribute],
                                     dest_attrs: list[Attribute],
                                     force: bool=False):
    """Update attributes."""
    check_input_attrs(source_attrs, dest_attrs)
    [set_dest_attr_from_source(s, d, force=force) for s, d in zip(source_attrs,
                                                                  dest_attrs)]


def hide_item(item: Transform):
    if not item:
        LOGGER.warning(f'{item} does not exist.')
        return
    item.v.set(False)


def hide_items(*items):
    for item in items:
        hide_item(item)


def show_item(item: Transform):
    if not item:
        LOGGER.warning(f'{item} does not exist.')
        return
    item.v.set(True)


def show_items(*items):
    for item in items:
        show_item(item)


def copy_attributes(source_item, destination_item, copy_value=False):
    """
    Copy attributes.

    From source_item to destination_item
    (and copies the value as well if argument is provided as 'True')
    """
    if pm.objExists(source_item) == 0:
        raise NameError(f"source_item '{source_item}' doesn't exist.")

    if pm.objExists(destination_item) == 0:
        return
        raise NameError(f"destination_item '{destination_item}' doesn't exist.")

    # source_attrs = pm.listAttr(source_item, ud=True, m=False)
    source_attrs = get_node_attrs(source_item)
    if not source_attrs:
        msg = f'No source_attrs found from source_item {source_item}.'
        LOGGER.error(msg)
        raise RuntimeError(msg)

    # output = None
    for source_attr in source_attrs:
        source_attr_full = '.'.join([source_item, source_attr])
        # Attr Type
        attr_type = pm.getAttr(source_attr_full, typ=True)

        # Attr Value
        tmp_value = pm.getAttr(source_attr_full)
        value = tmp_value
        if attr_type in MULTI_ATTRIBUTE_TYPES:
            if isinstance(tmp_value, list):
                value = tuple(tmp_value[0])

        # Attr Default Value
        default_value = pm.addAttr(source_attr_full, q=True, dv=True)

        # Attr Parent
        parent = pm.addAttr(source_attr_full, q=True, p=True)

        new_attr = None
        if parent == source_attr:
            if attr_type != 'string':
                pm.addAttr(destination_item, ln=source_attr, at=attr_type)
                new_attr = pm.PyNode(f'{destination_item}.{source_attr}')

                if attr_type in MULTI_ATTRIBUTE_TYPES:
                    source_sub_attrs = pm.listAttr(source_attr_full, m=True)
                    if source_sub_attrs[0] == source_attr:
                        source_sub_attrs.pop(0)

                    for source_sub_attr in source_sub_attrs:
                        source_sub_attr_full = f'{source_item}.' \
                                               f'{source_sub_attr}'

                        # Sub Attr Type
                        sub_attr_type = pm.getAttr(source_sub_attr_full,
                                                   typ=True)
                        pm.addAttr(destination_item, ln=source_sub_attr,
                                   at=sub_attr_type, p=source_attr)
                        new_sub_attr = pm.PyNode(
                            f'{destination_item}.{source_sub_attr}')

            elif attr_type == 'string':
                pm.addAttr(destination_item, ln=source_attr, dt=attr_type)
                new_attr = pm.PyNode(f'{destination_item}.{source_attr}')
            else:
                RuntimeError('No attribute could be created.')

        if pm.objExists(new_attr):
            new_attr.set(cb=True, k=True)

            if copy_value:
                if attr_type == 'string':
                    new_attr.set(value, type='string')
                elif attr_type in MULTI_ATTRIBUTE_TYPES:
                    new_attr.set(*value)
                    # pm.setAttr(
                    #     destination_attr_full, *value)
                else:
                    new_attr.set(value)

    destination_attrs = get_node_attrs(destination_item)
    compare_attribute_lists(source_attrs, destination_attrs)
