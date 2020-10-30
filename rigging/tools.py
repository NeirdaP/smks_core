"""Rigging Tools module."""
import logging
import maya.cmds as mc


def connect_mult(input1, input2, output):
    name = '{}_mult'.format(output.split('.')[-1])
    logging.info('Creating a multDoubleLinear node nammed {}'.format(name))
    mult = mc.createNode('multDoubleLinear', n=name)
    mc.connectAttr(input1, '{}.input1'.format(mult))
    mc.connectAttr(input2, '{}.input2'.format(mult))
    mc.connectAttr('{}.output'.format(mult), output)


# def parent(child, parent):
#     return mc.parent(child, parent)[0]
