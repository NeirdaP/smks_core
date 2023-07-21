import maya.cmds
import smks_core.rigging.blendshape_tools
import smks_core.utils.maya.attributes.add
from smks_core.utils.maya import attributes, blendshapes
from smks_core.logging import SPACE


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
        print(('{}transform: {}').format(SPACE, transform))

        smks_core.rigging.blendshape_tools.add_input_blendshape([transform, model], front_of_chain=True)

        # Offset instance
        mult = maya.cmds.createNode(
            'multDoubleLinear', n='{}_mult'.format(transform))
        maya.cmds.connectAttr(length_ref_attr, '{}.input1'.format(mult))

        maya.cmds.setAttr('{}.input2'.format(mult), i)

        add = maya.cmds.createNode('addDoubleLinear', n='_add')
        maya.cmds.connectAttr(
            '{}.output'.format(mult), '{}.input1'.format(add))
        maya.cmds.connectAttr(
            '{}.tx'.format(model), '{}.input2'.format(add))
        maya.cmds.connectAttr(
            '{}.output'.format(add), '{}.tx'.format(transform))

        transforms.append(transform)

    print(('Created {} items'.format(len(transforms))))
    print(('transforms: {}').format(transforms))

    maya.cmds.parent(transforms, grp)
    return transforms


def bind_rotations(perimeter_items=[], global_curve, turn_to_angle_mult):
    '''
    connects jnt_nulls rotation X with a specific ratio depending on given
    perimeter_items  and global_curve
    '''

    # input_item ##############################################################
    # perimeter_items = maya.cmds.ls(sl=True)
    # global_curve = 'r_caterpillar_path_crv'
    # turn_to_angle_mult = 'r_caterpillar_turn_to_angle_mult'

    turn_attr = global_curve.replace('path_crv', 'anim.turns')
    jnt_null = item.replace('perimeter', 'null')
    turns_md_name = item.replace('perimeter', 'turns_md')

    for item in perimeter_items:
        # Perimeter
        perimeter_attr = smks_core.utils.maya.attributes.add.add_attr(item, 'double', 'perimeter')
        curve_info = maya.cmds.arclen(item, ch=True)
        maya.cmds.connectAttr(
            '{}.arcLength'.format(curve_info), perimeter_attr)

        # Turns
        turn_ratio_attr = smks_core.utils.maya.attributes.add.add_attr(item, 'double', 'turn_ratio')
        turns_md = maya.cmds.createNode(
            'multiplyDivide', name='{}_distance_md'.format(item))
        maya.cmds.setAttr('{}.operation'.format(turns_md), 2)
        global_curve_info = maya.cmds.arclen(global_curve, ch=True)
        print('global_curve_info: {}'.format(global_curve_info))
        maya.cmds.connectAttr(
            '{}.arcLength'.format(global_curve_info),
            '{}.input1X'.format(turns_md))
        maya.cmds.connectAttr(perimeter_attr, '{}.input2X'.format(turns_md))
        maya.cmds.connectAttr('{}.outputX'.format(turns_md), turn_ratio_attr)

        mult = maya.cmds.createNode('multDoubleLinear', n=turns_md_name)
        maya.cmds.connectAttr(
            '{}.output'.format(turn_to_angle_mult), '{}.input1'.format(mult))
        maya.cmds.connectAttr(turn_ratio_attr, '{}.input2'.format(mult))
        maya.cmds.connectAttr(
            '{}.output'.format(mult), '{}.rx'.format(jnt_null), force=True)
