import pymel.core as pm
# import maya.cmds

from smks_core.logging import LOGGER, SPACE

from smks_core.utils.maya.decorators import undoable
from smks_core.utils.maya.attributes.add import add_attr

AXES = ('X', 'Y', 'Z')
COLORS = ('R', 'G', 'B')


@undoable
def create_switch_attribute(master_item, attr_name, inputs,
                            add_output_attr=True,
                            cascade=False, labels=None):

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

    # Create switch_attr
    en = ':'.join(name_particles)
    switch_attr = add_attr(master_item, 'enum', f'{attr_name}_switch', en=en,
                           dv=None)
    LOGGER.debug(f'Created switch_attr: {switch_attr}')

    output_attr = None
    if add_output_attr:
        # Create output attr
        output_attr = add_attr(master_item, 'double', f'{attr_name}_output')
        LOGGER.debug(f'Created output_attr: {output_attr}')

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
        cnd_name = '_'.join(
            (short_master_name, attr_name, 'switch', name_particle, 'cnd'))

        # Create condition node
        cnd = pm.createNode('condition', n=cnd_name)
        LOGGER.debug(f'{SPACE * 2}cnd: {cnd}')

        # Condition settings
        # attributes.connect_attribute(switch_attr, '.'.join((cnd, 'firstTerm')))
        pm.connectAttr(switch_attr, cnd.firstTerm)
        # pm.setAttr('.'.join((cnd, 'secondTerm')), index)
        cnd.secondTerm.set(index)

        # Connect condition nodes together in cascade

        # attributes.connect_attribute('.'.join((cnd, 'outColorR')), input_name)
        LOGGER.info(f'cnd.outColorR: {cnd.outColorR}')
        LOGGER.info(f'input_name: {input_name}')
        pm.connectAttr(cnd.outColorR, input_name)
        # pm.setAttr('{}.colorIfTrue'.format(cnd), 1, 1, 1)
        cnd.colorIfTrue.set([1, 1, 1])

        if not index:
            # Set the first condition node's colorIfFalse attribute to 0
            # pm.setAttr('{}.colorIfFalse'.format(cnd), 0, 0, 0)
            cnd.colorIfFalse.set([0, 0, 0])
        else:
            if cascade:
                # Connect condition nodes together in cascade
                # attributes.connect_attribute(
                #     '.'.join((cnds[-1], 'outColor')),
                #     '.'.join((cnd, 'colorIfFalse')))
                pm.connectAttr(cnds[-1].outColor, cnd.colorIfFalse)
            else:
                # pm.setAttr('{}.colorIfFalse'.format(cnd), 0, 0, 0)
                cnd.colorIfFalse.set([0, 0, 0])

        cnds.append(cnd)
        index += 1

    # Use last condition node's outColor as function output
    # attributes.connect_attribute(
    #     '.'.join((cnds[-1], 'outColorR')), output_attr)

    if output_attr:
        pm.connectAttr(cnds[-1].outColorR, output_attr)

    return switch_attr, output_attr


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
        labels_msg = ('Please provide labels for each desired output '
                      f'attribute. {len(labels)}')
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
    output_attrs = add_attr(master_item, 'double3', f'{attr_name}_output',
                            children=AXES)
    sub_attrs = list(output_attrs[1:])
    for attr, color in zip(sub_attrs, COLORS):
        pm.connectAttr(f'{cnds[-1]}.outColor{color}', attr)

    return switch_attr, output_attrs
