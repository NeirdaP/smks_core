import maya.cmds

from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.maya.nodes.attributes.add import add_attr
from smks_core.src.maya.rigging.blendshape_tools import add_input_blendshape


def create_aligned_duplicates(number, model, length_ref_attr, instance=True):

    # Instanciate n times
    transforms = []
    grp = maya.cmds.group(empty=True, n='caterpillar_grp')
    model_parent = maya.cmds.listRelatives(model, p=True)[0]
    maya.cmds.parent(grp, model_parent, r=True)
    maya.cmds.parent(grp, w=True)
    for i in range(number):
        transform = ''
        if instance:
            transform = maya.cmds.instance(model)[0]
        else:
            transform = maya.cmds.duplicate(model, rr=True)[0]
        print(f'{SPACE}transform: {transform}')

        add_input_blendshape([transform, model], front_of_chain=True)

        # Offset instance
        mult = maya.cmds.createNode('multDoubleLinear', n=f'{transform}_mult')
        maya.cmds.connectAttr(length_ref_attr, f'{mult}.input1')

        maya.cmds.setAttr(f'{mult}.input2', i)

        add = maya.cmds.createNode('addDoubleLinear', n='_add')
        maya.cmds.connectAttr(f'{mult}.output', f'{add}.input1')
        maya.cmds.connectAttr(f'{model}.tx', f'{add}.input2')
        maya.cmds.connectAttr(f'{add}.output', f'{transform}.tx')

        transforms.append(transform)

    print(f'Created {len(transforms)} items')
    print(f'transforms: {transforms}')

    maya.cmds.parent(transforms, grp)
    return transforms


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
