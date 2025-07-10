from typing import List

import pymel.core as pm
from maya import cmds

from smks_core.src.logging.constants import SPACE
from smks_core.src.logging.singletons import LOGGER

from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.nodes.attributes.add import add_attr
from smks_core.src.maya.nodes.attributes.attribute_types import BoolAttr
from smks_core.src.maya.nodes.attributes.custom_attribute import (
    CustomAttribute)
from smks_core.src.maya.nodes.attributes.enums import MayaAttributeType
from smks_core.src.maya.nodes.attributes.utils import add_model_attribute

AXES = ('X', 'Y', 'Z')
COLORS = ('R', 'G', 'B')


# region
@undoable
def create_visibility_attribute(leader_item: str,
                                visibility_attr_model: CustomAttribute,
                                inputs: List[str]) -> str:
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
# endregion


# region Private Functions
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
# endregion
