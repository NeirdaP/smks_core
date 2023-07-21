"""Rig Wheel Module."""
import smks_core.utils.maya.attributes.add
from smks_core.logging import LOGGER
# import maya.cmds
import pymel.core as pm
from smks_core.utils.maya import attributes
from smks_core.utils.maya import decorators
from smks_core.naming_conventions import DEFAULT_WHEEL_BLEND_ATTR_NAME


def _rig_wheel(
        radius_value, translate_input, rotation_attr, blend_controller,
        rotation_sign=1, blend_attr_name=DEFAULT_WHEEL_BLEND_ATTR_NAME):
    """Rig Wheel."""
    # 2Pi * radius
    # Calculate the wheel Perimeter with a multDoubleLinear
    nice_name = str(rotation_attr).replace('.', '_')
    perimeter_mult = pm.createNode(
        'multDoubleLinear', name='{}_perimeter_mult'.format(nice_name))

    # Calculate the amount of turns to apply with a multiplyDivide node
    turns_md = pm.createNode(
        'multiplyDivide', name='{}_turns_md'.format(nice_name))

    # Add a blending mult node
    rotation_mult = pm.createNode(
        'multDoubleLinear', name='{}_rotation_mult'.format(nice_name))

    # Add a blending mult node
    blend_mult = pm.createNode(
        'multDoubleLinear', name='{}_blend_mult'.format(nice_name))

    LOGGER.debug('blend_controller: {}'.format(blend_controller))

    blend_attr = '{}.{}'.format(blend_controller, blend_attr_name)

    if not pm.objExists(blend_attr):
        LOGGER.debug('Adding blend_attr {} to blend_controller...'.format(
            blend_attr))
        blend_attr = smks_core.utils.maya.attributes.add.add_attr(
            blend_controller, 'double', blend_attr_name, min_value=0,
            max_value=1, dv=1)
    else:
        raise RuntimeError('blend_attr {} already exists.'.format(blend_attr))
    LOGGER.debug('blend_attr: {}'.format(blend_attr))

    # Set Values
    # pm.setAttr(blend_attr, 1)
    blend_attr.set(1)

    # Set Radius into input1
    # pm.setAttr('{}.input1'.format(perimeter_mult), radius_value)
    perimeter_mult.input1.set(radius_value)

    LOGGER.debug('rotation_sign: {}'.format(rotation_sign))
    rotation_ratio = 360 * rotation_sign
    LOGGER.debug('rotation_ratio: {}'.format(rotation_ratio))

    # pm.setAttr('{}.input2'.format(rotation_mult), rotation_ratio)
    rotation_mult.input2.set(rotation_ratio)

    # set 2*Pi into input 2
    # pm.setAttr(
    #     '{}.input2'.format(perimeter_mult), 6.283185307179586476925286766559)
    perimeter_mult.input2.set(6.283185307179586476925286766559)

    # Set operation to divide
    # pm.setAttr('{}.operation'.format(turns_md), 2)
    turns_md.operation.set(2)

    connections = [
        (translate_input, turns_md.input1X),
        (perimeter_mult.output, turns_md.input2X),
        (blend_attr, blend_mult.input1),
        (turns_md.outputX, rotation_mult.input1),
        (rotation_mult.output, blend_mult.input2),
        (blend_mult.output, rotation_attr),
    ]
    for source, destination in connections:
        pm.connectAttr(source, destination)


@decorators.undoable
def rig_wheel(*args, **kwargs):
    """Rig Wheel."""
    _rig_wheel(*args, **kwargs)


# def rig_wheel(input_circle, name='wheel#'):
#     logger = LOGGER.getLogger('rig_wheel')
#     logger.setLevel(LOGGER.DEBUG)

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
