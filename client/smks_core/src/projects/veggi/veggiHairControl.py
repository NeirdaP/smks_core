from smks_core.src.logging.singletons import LOGGER
import maya.cmds as cmds
from math import pow, sqrt


def hair_control(
        bound_jnt='l_hair2_1_skin',
        head_anim='c_head_anim',
        eyes='c_eyes_skin',
        hair_pattern='*hair*1_anim'):
    '''
    Hair controler script: for each hair:
    Creates Up, Side, Twist and Close movements linked to one controler
    '''

    # Check whatever input item is mandatory
    input_items = (
        (bound_jnt, 'bound_jnt'),
        (head_anim, 'head_anim'),
        (eyes, 'eyes'),
    )
    for input_item, variable_name in input_items:
        if not cmds.objExists(bound_jnt):
            raise RuntimeError(
                "Input {} (given item: '{}') doesnt exists!"
                .format(variable_name, bound_jnt))

    # init logger
    logger = LOGGER.getLogger('hair_control')
    logger.setLevel(LOGGER.DEBUG)

    # Setting up all needed elements
    hairs = cmds.ls(hair_pattern, sn=True)
    if hairs:
        logger.debug('hairs ({}):'.format(len(hairs)))

    offset_grps = []
    bounce_offsets = []
    for hair in hairs:
        logger.debug('    -{}'.format(hair))
        # Create offset groups with same pivots and same orients
        hair_parent = cmds.listRelatives(hair, p=1)[0]
        offset_grp = cmds.group(em=1, r=1, n='_'.join((hair, 'offset', 'grp')))
        cmds.parent(offset_grp, hair, r=1)
        cmds.parent(offset_grp, hair_parent)
        cmds.parent(hair, offset_grp)

        # Create bounce objects with similar orient axis
        bounce_offset = cmds.duplicate(
            bound_jnt, po=1, n='_'.join((hair, 'bounce', 'offset')))[0]
        cmds.parent(bounce_offset, w=1)

        # Place bounce objects at each hair's pivots
        h_pos = cmds.xform(hair, q=1, ws=1, t=1)
        cmds.xform(bounce_offset, t=h_pos, ws=1)
        h_parent_null = cmds.listRelatives(hair_parent, p=1)[0]
        cmds.parent(bounce_offset, h_parent_null)
        cmds.setAttr('{}.jointOrientX'.format(bounce_offset), 0)
        cmds.setAttr('{}.jointOrientZ'.format(bounce_offset), 90)
        cmds.parent(hair_parent, bounce_offset)

        offset_grps.append(offset_grp)
        bounce_offsets.append(bounce_offset)

    logger.debug('offset_grps ({}): {}'.format(len(offset_grps), offset_grps))
    logger.debug(
        'bounce_offsets ({}): {}'.format(len(bounce_offsets), bounce_offsets))

    # Create null controler
    hair_anim_name = '_'.join(('hair', 'anim'))
    hair_anim_null_name = '_'.join((hair_anim_name, 'null'))

    hair_anim = cmds.circle(n=hair_anim_name, ch=0, nr=(1, 0, 0))[0]
    cmds.setAttr('{}.overrideEnabled'.format(hair_anim), 1)
    cmds.setAttr('{}.overrideColor'.format(hair_anim), 14)
    cvs = cmds.ls('{}.cv[*]'.format(hair_anim))
    cmds.xform(cvs, s=(float(5), float(5), float(5)))

    # Place null controler
    hair_anim_null = cmds.group(hair_anim, n=hair_anim_null_name)
    po1 = cmds.pointConstraint('l_hair2_3_skin', hair_anim_null, mo=0)
    po2 = cmds.pointConstraint('r_hair2_3_skin', hair_anim_null, mo=0)
    cmds.delete(po1, po2)

    dist1 = cmds.xform(eyes, q=True, t=True, ws=True)
    dist2 = cmds.xform(hair_anim_null, q=True, t=True, ws=True)
    distance = sqrt(
        pow(dist1[0] - dist2[0], 2) +
        pow(dist1[1] - dist2[1], 2) +
        pow(dist1[2] - dist2[2], 2))
    aim = cmds.aimConstraint(eyes, hair_anim_null)
    cmds.delete(aim)

    # Set appropriate translation
    for axis, sign, denominator in (('Y', 1, 4), ('Z', -1, 2)):
        translate_attr = '{}.translate{}'.format(hair_anim_null, axis)
        logger.debug('translate_attr: {}'.format(translate_attr))

        old_value = cmds.getAttr(translate_attr)
        logger.debug('old_value: {}'.format(old_value))

        value = old_value + sign * (distance / denominator)
        logger.debug('value: {}'.format(value))

        cmds.setAttr(translate_attr, value)

    cmds.parent(hair_anim_null, head_anim)

    # Create MultiplyDivide node and connect it to the controler
    md = 'hair_anim_MD'
    if not cmds.objExists(md):
        md = cmds.createNode('multiplyDivide', n=md)

    # Connect and set md inputs
    for axis, value in (('X', 3), ('Y', 2), ('Z', -2)):
        cmds.connectAttr(
            '{}.translate{}'.format(hair_anim, axis),
            '{}.input1{}'.format(md, axis))
        cmds.setAttr('{}.input2{}'.format(md, axis), value)

    # Connect offset groups to the MultiplyDivide node
    for o in offset_grps:
        cmds.connectAttr('.'.join((md, 'outputX')), '.'.join((o, 'rotateZ')))

    # Connect bounce offsets to the MultiplyDivide node
    for b in bounce_offsets:
        cmds.connectAttr('.'.join((md, 'outputY')), '.'.join((b, 'rotateZ')))
        cmds.connectAttr('.'.join((md, 'outputZ')), '.'.join((b, 'rotateY')))
        cmds.connectAttr(
            '.'.join((hair_anim, 'rotateX')), '.'.join((b, 'rotateX')))

    # Lock unused controler's attributes
    attributes = ('rotateY', 'rotateZ', 'scaleX', 'scaleY', 'scaleZ')
    for a in attributes:
        cmds.setAttr('.'.join((hair_anim, a)), lock=1)
