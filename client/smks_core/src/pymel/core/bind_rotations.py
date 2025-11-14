import maya.cmds

from smks_core.src.pymel.core.nodes.attributes.utils import add_attr


def bind_rotations(perimeter_items: tuple, global_curve, turn_to_angle_mult):
    """
    connects jnt_nulls rotation X with a specific ratio depending on given
    perimeter_items  and global_curve
    Args:
        perimeter_items:
        global_curve:
        turn_to_angle_mult:

    Returns:

    """

    # input_item ##############################################################
    # perimeter_items = maya.cmds.ls(sl=True)
    # global_curve = 'r_caterpillar_path_crv'
    # turn_to_angle_mult = 'r_caterpillar_turn_to_angle_mult'

    turn_attr = global_curve.replace('path_crv', 'anim.turns')
    jnt_null = item.replace('perimeter', 'null')
    turns_md_name = item.replace('perimeter', 'turns_md')

    for item in perimeter_items:
        # Perimeter
        perimeter_attr = add_attr(item, 'double', 'perimeter')
        curve_info = maya.cmds.arclen(item, ch=True)
        maya.cmds.connectAttr(f'{curve_info}.arcLength', perimeter_attr)

        # Turns
        turn_ratio_attr = add_attr(item, 'double', 'turn_ratio')
        turns_md = maya.cmds.createNode('multiplyDivide',
                                        name=f'{item}_distance_md')
        maya.cmds.setAttr(f'{turns_md}.operation', 2)
        global_curve_info = maya.cmds.arclen(global_curve, ch=True)
        print('global_curve_info: {}'.format(global_curve_info))
        maya.cmds.connectAttr(f'{global_curve_info}.arcLength',
                              f'{turns_md}.input1X')
        maya.cmds.connectAttr(perimeter_attr, f'{turns_md}.input2X')
        maya.cmds.connectAttr(f'{turns_md}.outputX', turn_ratio_attr)

        mult = maya.cmds.createNode('multDoubleLinear', n=turns_md_name)
        maya.cmds.connectAttr(f'{turn_to_angle_mult}.output', f'{mult}.input1')
        maya.cmds.connectAttr(turn_ratio_attr, f'{mult}.input2')
        maya.cmds.connectAttr(f'{mult}.output', f'{jnt_null}.rx', force=True)
