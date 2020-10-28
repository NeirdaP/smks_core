"""Rigging Tools module."""
import maya.cmds as mc


def connect_mult(input1, input2, output):
    mult = mc.createNode('multDoubleLinear', n='{}_mult'.format(output))
    mc.connectAttr(input1, '{}.input1'.format(mult))
    mc.connectAttr(input2, '{}.input2'.format(mult))
    mc.connectAttr('{}.output'.format(mult), output)


# def parent(child, parent):
#     return mc.parent(child, parent)[0]
