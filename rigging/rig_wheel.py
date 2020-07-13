"""Rig Wheel Module."""
import logging
import maya.cmds
from smks_core.utils.maya import attributes
from . import name


DEFAULT_BLEND_ATTR = name.get_roll_attr_name()


def _rig_wheel(
        radius_value, translate_input, rotation_attr, blend_controller,
        rotation_sign=1, blend_attr_name=DEFAULT_BLEND_ATTR):
    """Rig Wheel."""
    # 2Pi * radius
    # Calculate the wheel Perimeter with a multDoubleLinear
    perimeter_mult = maya.cmds.createNode(
        'multDoubleLinear', name='{}_perimeter_mult'.format(rotation_attr))

    # Calculate the amount of turns to apply with a multiplyDivide node
    turns_md = maya.cmds.createNode(
        'multiplyDivide', name='{}_turns_md'.format(rotation_attr))

    # Add a blending mult node
    rotation_mult = maya.cmds.createNode(
        'multDoubleLinear', name='{}_rotation_mult'.format(rotation_attr))

    # Add a blending mult node
    blend_mult = maya.cmds.createNode(
        'multDoubleLinear', name='{}_blend_mult'.format(rotation_attr))

    blend_attr = '.'.join([blend_controller, blend_attr_name])
    logging.debug(
        'Adding blend_attr {} to blend_controller...'.format(blend_attr))

    logging.debug('blend_controller: {}'.format(blend_controller))

    if not maya.cmds.objExists(blend_attr):
        blend_attr = attributes.add_attr(
            blend_controller, 'double', blend_attr_name, min_value=0,
            max_value=1, dv=1)
    else:
        raise RuntimeError('blend_attr {} already exists.'.format(blend_attr))
    logging.debug('blend_attr: {}'.format(blend_attr))

    # Set Values
    maya.cmds.setAttr(blend_attr, 1)

    # Set Radius into input1
    maya.cmds.setAttr('{}.input1'.format(perimeter_mult), radius_value)

    logging.debug('rotation_sign: {}'.format(rotation_sign))
    rotation_ratio = 360 * rotation_sign
    logging.debug('rotation_ratio: {}'.format(rotation_ratio))

    maya.cmds.setAttr('{}.input2'.format(rotation_mult), rotation_ratio)

    # set 2*Pi into input 2
    maya.cmds.setAttr(
        '{}.input2'.format(perimeter_mult), 6.283185307179586476925286766559)

    # Set operation to divide
    maya.cmds.setAttr('{}.operation'.format(turns_md), 2)

    connections = [
        (translate_input, '{}.input1X'.format(turns_md)),
        ('{}.output'.format(perimeter_mult), '{}.input2X'.format(turns_md)),
        (blend_attr, '{}.input1'.format(blend_mult)),
        ('{}.outputX'.format(turns_md), '{}.input1'.format(rotation_mult)),
        ('{}.output'.format(rotation_mult), '{}.input2'.format(blend_mult)),
        ('{}.output'.format(blend_mult), rotation_attr),
    ]

    for source, destination in connections:
        maya.cmds.connectAttr(source, destination)


def rig_wheel(*args, **kwargs):
    """Rig Wheel."""
    maya.cmds.undoInfo(openChunk=True)
    try:
        _rig_wheel(*args, **kwargs)
    finally:
        maya.cmds.undoInfo(closeChunk=True)

# def rig_wheel(input_circle, name='wheel#'):
#     logger = logging.getLogger('rig_wheel')
#     logger.setLevel(logging.DEBUG)

#     # Get Center from circle
#     maya.cmds.xform(input_circle, q=True, ws=True, t=True)

#     # Get Circle shape
#     shapes = maya.cmds.listRelatives(input_circle, c=True, s=True)

#     if not shapes:
#         raise IndexError('Expected a shape.')
#     else:
#         if len(shapes) > 1:
#             raise IndexError(
#                 'Expected a single shape (found {}).'.format(len(shapes)))

#     # Get makeNurbCircle node
#     make_circle_node = maya.cmds.listConnections(
#         input_circle, type='makeNurbCircle')
#     logger.debug('make_circle_node: {}'.format(make_circle_node))

#     # Get Radius
#     radius = maya.cmds.getAttr('{}.radius'.format(make_circle_node))
#     logger.debug('radius: {}'.format(radius))

#     # Get Circle Normal
#     normal = maya.cmds.getAttr('{}.normal'.format(make_circle_node))
#     logger.debug('normal: {}'.format(normal))

#     controller = maya.cmds.createNode('joint', name='{}_anim'.format(name))
#     logger.debug('controller: {}'.format(controller))

#     return controller
