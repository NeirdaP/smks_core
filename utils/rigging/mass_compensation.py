import maya.cmds


def add_mass_compensation(input_attr, base_name):
    '''
    y = 1/x^0.5
    z = 1/x^0.5
    '''
    if not base_name:
        base_name = '{}_mass_compensation'.format(input_attr)
    # Square Root Multiply Divide
    sqrt_md = maya.cmds.createNode(
        'multiplyDivide', name='_'.join([base_name, 'sqrt', 'md']))
    maya.cmds.setAttr('{}.operation'.format(sqrt_md), 3)
    maya.cmds.setAttr('{}.input2X'.format(sqrt_md), .5)
    maya.cmds.connectAttr(input_attr, '{}.input1X'.format(sqrt_md))

    # Mass Compensation Multiply Divide
    mass_comp_md = maya.cmds.createNode(
        'multiplyDivide',
        name='_'.join([base_name, 'mass', 'comp', 'md']))
    maya.cmds.setAttr('{}.operation'.format(mass_comp_md), 2)
    maya.cmds.setAttr('{}.input1X'.format(mass_comp_md), 1)
    maya.cmds.connectAttr(
        '{}.outputX'.format(sqrt_md), '{}.input2X'.format(mass_comp_md))

    return '{}.outputX'.format(mass_comp_md)
