"""Squash Module."""
from smks_core.src.logging.constants import SPACE
from smks_core.src.logging.singletons import LOGGER
import pymel.core as pm
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.nodes.dag.shapes.colors.utils import set_color
from smks_core.src.maya.naming_conventions.constants import DEFAULT_NAMING_CONVENTION
from smks_core.src.maya.nodes.attributes.connections import (break_connections,
                                                             connect_attributes)
from smks_core.src.maya.rigging.utils import create_controller
from smks_core.src.maya.pymel_scene import get_selected_transforms


@undoable
def create_squash(item, scale=(1, ) * 3,
                  naming_convention=DEFAULT_NAMING_CONVENTION):
    """Add a Squash Controller."""
    if not pm.objExists(item):
        raise NameError("Input item '{}' doesn't exist.".format(item))

    item_short = item.split('|')[-1]
    # Get base_name from item
    name_parts = item_short.split('_')
    if name_parts[-1] in ('anim', 'skin' 'jnt', 'ribbonJnt', 's'):
        del name_parts[-1]

    name_parts.append('squash')
    base_name = '_'.join(name_parts)
    LOGGER.debug('base_name: {}'.format(base_name))

    # Create squash_null
    squash_null = pm.group(em=True, n=naming_convention.get_name(base_name,
                                                                 'transform'))
    pm.parent(squash_null, item, relative=True)

    # get item_parent
    if item.getParent():
        LOGGER.debug('item_parent: {}'.format(item.getParent()))
        pm.parent(squash_null, item.getParent())
    else:
        pm.parent(squash_null, world=True)
    LOGGER.debug('squash_null: {}'.format(squash_null))

    # Create squash_anim
    # squash_anim_name = '_'.join((base_name, 'anim'))
    # squash_anim_name = '_'.join((base_name, 'anim'))
    # LOGGER.debug('squash_anim_name: {}'.format(squash_anim_name))
    # mel_cmd = (
    #     'amSrc(amPath()+"amCreateObject.mel");'
    #     'amCreateObject("cube", <<1,0,0>>, 10, "{}");'
    #     .format(squash_anim_name))
    # print mel_cmd
    # squash_anim = maya.mel.eval(mel_cmd)

    squash_anim = create_controller('Cube', name=base_name, suffix=None,
                                    # direction=(0, 1, 0),
                                    scale=scale,
                                    naming_convention=naming_convention)

    set_color(squash_anim, 'orange')
    pm.parent(squash_anim, squash_null, relative=True)
    LOGGER.debug('squash_anim: {}'.format(squash_anim))

    # Create pivot_null
    pivot_null = pm.group(em=True, n=naming_convention.get_name(
        '{}_pivot'.format(base_name), 'transform'))
    pm.parent(pivot_null, squash_null, relative=True)
    LOGGER.debug('pivot_null: {}'.format(pivot_null))

    # Create item_null
    item_null = pm.group(em=True, n=naming_convention.get_name(
        '{}_item'.format(base_name), 'transform'))
    pm.parent(item_null, pivot_null, relative=True)
    pm.parent(item, item_null)
    LOGGER.debug('item_null: {}'.format(item_null))

    # Create multiplyDivide nodes (rot_md, scale_md, sqn_md and sqscl_md)
    mds = []
    for function in ('rot', 'scl', 'sqn', 'sqscl'):
        md = pm.createNode('multiplyDivide', n=naming_convention.get_name(
            '_'.join((base_name, function)), 'multiplyDivide'))
        # pm.setAttr('.'.join((md, 'operation')), 1)
        md.operation.set(1)
        mds.append(md)
    rot_md, scale_md, sqn_md, sqscl_md = mds

    # Create plus minus average
    pma = pm.createNode('plusMinusAverage', n=naming_convention.get_name(
        '{}_pivotMove'.format(base_name), 'plusMinusAverage'))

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
        LOGGER.debug('{}- src_parts: {}'.format(SPACE, src_parts))
        LOGGER.debug('{}- dest_parts: {}'.format(SPACE, dest_parts))
        src = '.'.join([str(_) for _ in src_parts])
        dest = '.'.join([str(_) for _ in dest_parts])
        LOGGER.debug('{}- {} -> {}'.format(SPACE * 2, src, dest))
        connect_attributes([src], [dest])

    return item_null


def patch_squash(anim_jnt_null='c_head_anim_jnt_null',
                 squash_null='c_head_squash_null',
                 squash_anim='c_head_squash_anim',
                 pvt_null='c_head_pvt_null',
                 null='c_head_null',
                 anim='c_head_anim'):
    """Patch Squash."""
    # get children
    children = pm.listRelatives(anim, c=True)

    settings = ((children, pvt_null), (anim, anim_jnt_null),
                (squash_null, anim), # (squash_anim, squash_null),
                (pvt_null, anim),# (null, pvt_null),
                )
    for child, parent in settings:
        LOGGER.debug('parenting {} to {}...'.format(child, parent))
        pm.parent(child, parent)

    # break connections
    break_connections('{}.r'.format(pvt_null))


def add_squash_to_selected_transforms():
    selected_transforms = get_selected_transforms()
    for transform in selected_transforms:
        create_squash(transform)
