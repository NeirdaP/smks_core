"""Rig Wheel Module."""
import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.maya.decorators import undoable

from smks_core.maya.naming_conventions.constants import \
    DEFAULT_WHEEL_BLEND_ATTR_NAME

from smks_core.maya.nodes.attributes.add import add_attr
from smks_core.maya.nodes.enums import MayaNodeType


def _rig_wheel(radius_value, translate_input, rotation_attr, blend_controller,
               rotation_sign=1, blend_attr_name=DEFAULT_WHEEL_BLEND_ATTR_NAME):
    """

    Args:
        radius_value (float): radius value to calculate an accurate perimeter.
        translate_input (pm.Attribute):
        rotation_attr (pm.Attribute): rotation attribute that should receive
        the auto roll connection.
        blend_controller (pm.nt.Transform, pm.nt.Joint): controller
        rotation_sign (int): either 1 for positive or -1 for negative rotation.
        blend_attr_name (str):

    Returns:

    """
    # 2Pi * radius
    # Calculate the wheel Perimeter with a multDoubleLinear
    assert radius_value > 0, (f"Expected a positive radius_value, got: "
                              f"{radius_value}.")
    assert isinstance(translate_input, pm.Attribute), (
        f'Expected attribute, got: {translate_input}')
    assert isinstance(rotation_attr, pm.Attribute), (
        f'Expected attribute, got: {rotation_attr}')
    assert isinstance(blend_controller, (pm.nt.Transform, pm.nt.Joint)), (
        f'Expected attribute, got: {blend_controller}')
    assert rotation_sign in (-1, 1), f'Expected attribute, got: {rotation_sign}'
    assert isinstance(blend_attr_name, str), (f'Expected a str blend_attr_name,'
                                              f' got: {blend_attr_name}.')

    nice_name = str(rotation_attr).replace('.', '_')
    perimeter_mult = pm.createNode(MayaNodeType.MULT_DOUBLE_LINEAR,
                                   name=f'{nice_name}_perimeter_mult')

    # Calculate the amount of turns to apply with a multiplyDivide node
    turns_md = pm.createNode(MayaNodeType.MULTIPLY_DIVIDE,
                             name=f'{nice_name}_turns_md')

    # Add a blending mult node
    rotation_mult = pm.createNode(MayaNodeType.MULT_DOUBLE_LINEAR,
                                  name=f'{nice_name}_rotation_mult')

    # Add a blending mult node
    blend_mult = pm.createNode(MayaNodeType.MULT_DOUBLE_LINEAR,
                               name=f'{nice_name}_blend_mult')

    LOGGER.debug(f'blend_controller: {blend_controller}')

    blend_attr = f'{blend_controller}.{blend_attr_name}'

    if not pm.objExists(blend_attr):
        LOGGER.debug(f'Adding blend_attr {blend_attr} to blend_controller...')
        blend_attr = add_attr(blend_controller, 'double',
                              blend_attr_name, min_value=0, max_value=1, dv=1)
    else:
        raise RuntimeError(f'blend_attr {blend_attr} already exists.')
    LOGGER.debug(f'blend_attr: {blend_attr}')

    # Set Values
    blend_attr.set(1)

    # Set Radius into input1
    perimeter_mult.input1.set(radius_value)

    LOGGER.debug(f'rotation_sign: {rotation_sign}')
    rotation_ratio = 360 * rotation_sign
    LOGGER.debug(f'rotation_ratio: {rotation_ratio}')

    rotation_mult.input2.set(rotation_ratio)

    # set 2*Pi into input 2
    perimeter_mult.input2.set(6.283185307179586476925286766559)

    # Set operation to divide
    turns_md.operation.set(2)

    connections = [(translate_input, turns_md.input1X),
                   (perimeter_mult.output, turns_md.input2X),
                   (blend_attr, blend_mult.input1),
                   (turns_md.outputX, rotation_mult.input1),
                   (rotation_mult.output, blend_mult.input2),
                   (blend_mult.output, rotation_attr)]
    for source, destination in connections:
        pm.connectAttr(source, destination)


@undoable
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
