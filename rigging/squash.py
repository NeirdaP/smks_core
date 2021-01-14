"""Squash Module."""
import logging
# import maya.mel
# import maya.cmds as mc
import pymel.core as pm
from smks_core.utils.maya import attributes, decorators, display
from smks_core.rigging import name, rig_tools

SPACE = ' ' * 4


DEFAULT_NAMING_CONVENTION = name.DEFAULT_NAMING_CONVENTION


@decorators.undoable
def create_squash(item, naming_convention=DEFAULT_NAMING_CONVENTION):
    """Add a Squash Controller."""
    if not pm.objExists(item):
        raise NameError("Input item '{}' doesn't exist.".format(item))

    item_short = item.split('|')[-1]
    # Get base_name from item
    name_parts = item_short.split('_')
    if name_parts[-1] in ('anim', 'skin' 'jnt', 'ribbonJnt'):
        del name_parts[-1]
    basename = '_'.join(name_parts)
    squash_basename = '_'.join((basename, 'squash'))
    logging.debug('squash_basename: {}'.format(squash_basename))

    # get item_parent
    item_parents = pm.listRelatives(item, parent=True)
    item_parent = ''
    if item_parents:
        item_parent = item_parents[0]
    logging.debug('item_parent: {}'.format(item_parent))

    # Create squash_null
    squash_null_name = '_'.join((squash_basename, 'null'))
    squash_null = pm.group(em=True, n=squash_null_name)
    squash_null = pm.parent(squash_null, item, relative=True)[0]
    if item_parent:
        squash_null = pm.parent(squash_null, item_parent)[0]
    else:
        squash_null = pm.parent(squash_null, world=True)[0]
    logging.debug('squash_null: {}'.format(squash_null))

    # Create squash_anim
    squash_anim_name = '_'.join((squash_basename, 'anim'))
    logging.debug('squash_anim_name: {}'.format(squash_anim_name))
    # mel_cmd = (
    #     'amSrc(amPath()+"amCreateObject.mel");'
    #     'amCreateObject("cube", <<1,0,0>>, 10, "{}");'
    #     .format(squash_anim_name))
    # print mel_cmd
    # squash_anim = maya.mel.eval(mel_cmd)

    squash_anim = rig_tools.create_controller(
        'Sphere',
        name=squash_anim_name,
        suffix=None,
        # direction=(0, 1, 0),
        # scale=(1, ) * 3,
        naming_convention=naming_convention)

    display.set_color(squash_anim, 'orange')
    pm.parent(squash_anim, squash_null, relative=True)[0]
    logging.debug('squash_anim: {}'.format(squash_anim))

    # Create pivot_null
    pivot_null_name = '_'.join((squash_basename, 'pivot', 'null'))
    pivot_null = pm.group(em=True, n=pivot_null_name)
    pm.parent(pivot_null, squash_null, relative=True)[0]
    logging.debug('pivot_null: {}'.format(pivot_null))

    # Create item_null
    item_null_name = '_'.join((squash_basename, 'item', 'null'))
    item_null = pm.group(em=True, n=item_null_name)
    pm.parent(item_null, pivot_null, relative=True)[0]
    pm.parent(item, item_null)[0]
    logging.debug('item_null: {}'.format(item_null))

    # Create multiplyDivide nodes (rot_md, scale_md, sqn_md and sqscl_md)
    mds = []
    for function in ('rot', 'scl', 'sqn', 'sqscl'):
        md_name = '_'.join((squash_basename, function, 'md'))
        md = pm.createNode('multiplyDivide', n=md_name)
        # pm.setAttr('.'.join((md, 'operation')), 1)
        md.operation.set(1)
        mds.append(md)
    rot_md, scale_md, sqn_md, sqscl_md = mds

    # Create plus minus average
    pma_name = '_'.join((squash_basename, 'pivotMove', 'pma'))
    pma = pm.createNode('plusMinusAverage', n=pma_name)

    # Set values
    # pm.setAttr('.'.join((sqn_md, 'operation')), 3)   # POW
    # pm.setAttr('.'.join((sqn_md, 'input2')), -0.5, -0.5, -0.5)
    # pm.setAttr('.'.join((rot_md, 'input2')), -1, -1, -1)
    # pm.setAttr('.'.join((pma, 'operation')), 1)      # SUM
    sqn_md.operation.set(3)
    sqn_md.input2.set([-.5, ] * 3)
    rot_md.input2.set([-1, ] * 3)
    pma.operation.set(1)

    # Connect squash_anim rotates to pivot_null rotates
    connections = (
        ((squash_anim, 'r'), (pivot_null, 'r')),
        ((squash_anim, 'r'), (rot_md, 'input1')),
        ((rot_md, 'output'), (item_null, 'r')),
        ((squash_anim, 'scale'), (scale_md, 'input1')),
        ((scale_md, 'output'), (pivot_null, 'scale')),
        # ((item, 'scale'), (sqscl_md, 'input1')),
        ((sqscl_md, 'output'), (scale_md, 'input2')),
        ((squash_anim, 'scale'), (sqn_md, 'input1')),
        ((sqn_md, 'outputX'), (sqscl_md, 'input1Y')),
        ((sqn_md, 'outputX'), (sqscl_md, 'input2Z')),
        ((sqn_md, 'outputY'), (sqscl_md, 'input1X')),
        ((sqn_md, 'outputY'), (sqscl_md, 'input1Z')),
        ((sqn_md, 'outputZ'), (sqscl_md, 'input2X')),
        ((sqn_md, 'outputZ'), (sqscl_md, 'input2Y')),
        ((squash_anim, 'translate'), (pma, 'input3D[0]')),
        ((squash_anim, 'rotatePivot'), (pma, 'input3D[1]')),
        ((squash_anim, 'rotatePivotTranslate'), (pma, 'input3D[2]')),
        ((pma, 'output3D'), (pivot_null, 'rotatePivot')),
        ((pma, 'output3D'), (pivot_null, 'scalePivot')),
        ((pma, 'output3D'), (item_null, 'rotatePivot')),
        ((pma, 'output3D'), (item_null, 'scalePivot')),
    )
    for src_parts, dest_parts in connections:
        logging.debug('{}- src_parts: {}'.format(SPACE, src_parts))
        logging.debug('{}- dest_parts: {}'.format(SPACE, dest_parts))
        src = '.'.join([str(_) for _ in src_parts])
        dest = '.'.join([str(_) for _ in dest_parts])
        logging.debug('{}- {} -> {}'.format(SPACE * 2, src, dest))
        attributes.connect_attributes([src], [dest])

    return item_null


def patch_squash(
        anim_jnt_null='c_head_anim_jnt_null',
        squash_null='c_head_squash_null',
        squash_anim='c_head_squash_anim',
        pvt_null='c_head_pvt_null',
        null='c_head_null',
        anim='c_head_anim'):
    """Patch Squash."""
    # get children
    children = pm.listRelatives(anim, c=True)

    settings = (
        (children, pvt_null),
        (anim, anim_jnt_null),
        (squash_null, anim),
        # (squash_anim, squash_null),
        (pvt_null, anim),
        # (null, pvt_null),
    )
    for child, parent in settings:
        logging.debug('parenting {} to {}...'.format(child, parent))
        pm.parent(child, parent)

    # break connections
    attributes.break_connections('{}.r'.format(pvt_null))
