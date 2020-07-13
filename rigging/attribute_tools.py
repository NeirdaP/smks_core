"""Attribute Tools."""
import maya.cmds as mc
import logging


def blend_attributes(leader_attr, follower_attr):
    """Connect follower_attr = 1 - leader_attr."""
    logging.debug('follower_attr: {}'.format(follower_attr))
    logging.debug('leader_attr: {}'.format(leader_attr))

    mc.undoInfo(openChunk=True)
    try:
        mult = mc.createNode('multDoubleLinear', n='mult')
        add = mc.createNode('addDoubleLinear', n='add')

        mc.setAttr('.'.join([mult, 'input1']), -1)
        mc.connectAttr(leader_attr, '.'.join([mult, 'input2']))

        mc.setAttr('.'.join([add, 'input1']), 1)
        mc.connectAttr('.'.join([mult, 'output']), '.'.join([add, 'input2']))

        mc.connectAttr('.'.join([add, 'output']), follower_attr)
    finally:
        mc.undoInfo(closeChunk=True)

    return True