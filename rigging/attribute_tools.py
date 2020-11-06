"""Attribute Tools."""
import logging
# import maya.cmds as mc
import pymel.core as pm
from smks_core.utils.maya import decorators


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
