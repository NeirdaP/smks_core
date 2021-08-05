"""Attributes."""
import logging
import pymel.core as pm
from smks_core.utils.maya import attributes
from smks_core.utils.maya import decorators
from smks_core.rigging import naming

DEFAULT_NAMING_CONVENTION = naming.DEFAULT_NAMING_CONVENTION


def add_scale_attributes(item, naming_convention=DEFAULT_NAMING_CONVENTION):
    """
    Add two custom attributes to drive the X,Y and Z Scale value of given item
    such as:
    ScaleX = global_scale_attr * lineup_size_attr
    ScaleY = global_scale_attr * lineup_size_attr
    ScaleZ = global_scale_attr * lineup_size_attr
    """
    logging.info('Adding scale attributes to {}'.format(item))
    global_scale_attr = attributes.add_attr(
        item, attr_type='double', ln='globalScale', min_value=0.001, dv=1.0)
    lineup_size_attr = attributes.add_attr(
        item, attr_type='double', ln='lineupSize', min_value=0.001, dv=1.0)

    global_lineup_mdl = pm.createNode(
        'multDoubleLinear', n=naming_convention.get_name(
            core_name='global_lineup', item_type='multDoubleLinear',
            side=None))

    pm.connectAttr(global_scale_attr, global_lineup_mdl.input1)
    pm.connectAttr(lineup_size_attr, global_lineup_mdl.input2)

    pm.connectAttr(global_lineup_mdl.output, item.scaleX)
    pm.connectAttr(global_lineup_mdl.output, item.scaleY)
    pm.connectAttr(global_lineup_mdl.output, item.scaleZ)
    pm.setAttr(item.scale, lock=True)


@decorators.undoable
def blend_attributes(leader_attr, follower_attr):
    """Connect follower_attr = 1 - leader_attr."""
    logging.info('follower_attr: {}'.format(follower_attr))
    logging.info('leader_attr: {}'.format(leader_attr))
    if not leader_attr:
        raise RuntimeError("leader_attr cannot be: '{}'".format(
            leader_attr))
    if not pm.objExists(leader_attr):
        raise RuntimeError("leader_attr: '{}' does not exist".format(
            leader_attr))

    if not follower_attr:
        raise RuntimeError("follower_attr cannot be: '{}'".format(
            follower_attr))
    if not pm.objExists(follower_attr):
        raise RuntimeError("follower_attr: '{}' does not exist".format(
            follower_attr))
    leader_attr = pm.Attribute(leader_attr)
    follower_attr = pm.Attribute(follower_attr)
    logging.info('follower_attr: {}'.format(follower_attr))
    logging.info('leader_attr: {}'.format(leader_attr))

    mult = pm.createNode('multDoubleLinear', n='mult')
    add = pm.createNode('addDoubleLinear', n='add')

    # mc.setAttr('.'.join([mult, 'input1']), -1)
    mult.input1.set(-1)
    pm.connectAttr(leader_attr, mult.input2)

    # mc.setAttr('.'.join([add, 'input1']), 1)
    add.input1.set(1)
    # mc.connectAttr('.'.join([mult, 'output']), '.'.join([add, 'input2']))
    pm.connecAttr(mult.output, add.input2)

    # mc.connectAttr('.'.join([add, 'output']), follower_attr)
    pm.connectAttr(add.output, follower_attr)

    return True
