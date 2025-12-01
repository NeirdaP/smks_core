from typing import List

import pymel.core as pm
from pymel.core.nodetypes import Transform

from smks_core.src.pymel.core.nodes.attributes.utils import (add_attr,
                                                             create_switch_attribute)
from smks_core.src.maya.core.nodes.attributes.enums import MayaAttributeType
from smks_core.src.maya.core.nodes.dg.dg_create import dg_node
from smks_core.src.maya.core.nodes.dg import MayaDgType


def connect_visibility_grps(pattern='*pose*_grp', dv=0):
    print(f'pattern: {pattern}')
    master_item = pm.PyNode('position_anim')

    pose_grps = pm.ls(pattern, type='transform')
    print('pose groups from pattern:')
    for pose_grp in pose_grps:
        print(pose_grp)
    visibility_attrs = [_.v for _ in pose_grps]
    create_switch_attribute(master_item, 'pose', visibility_attrs,
                            add_switch_attr=False, cascade=False, labels=None,
                            dv=dv)


def patch_speed_lines(center_item: Transform, anims: List[Transform]):
    """
    example:
    import traceback
    import pymel.core as pm


    try:

        from maya_tools.src.lib.py_tools.projects.JOBS.patches.fx import patch_speed_lines
        patch_speed_lines('loc1')

    except Exception as e:
        traceback.print_exc()
    Args:
        center_item:
        anims:

    Returns:
    """
    global_length_attr = add_attr(center_item, MayaAttributeType.DOUBLE,
                                  'dashes_length', min_value=0, dv=1.0)
    global_width_attr = add_attr(center_item, MayaAttributeType.DOUBLE,
                                 'dashes_width', min_value=0, dv=1.0)


    # for jnt in pm.ls('*_skin', type='joint'):
    for anim in anims:
        # print(jnt)
        # anim = jnt.getParent()
        assert anim.name().endswith('_anim'), (f'Expected anim, got: '
                                               f'{anim.name()}')
        # anim_null = anim.getParent()
        # assert anim_null.name().endswith('_anim_null'), (f'Expected anim_null,'
        #                                                  f' got: '
        #                                                  f'{anim_null.name()}')
        # print(f'{get_(1)}anim_null: {anim_null}')
        # matrix = pm.xform(anim_null, q=True, ws=True, matrix=True)
        # tmp_aim_null = pm.createNode('transform',
        #                              n=f'{anim_null.name()}_anim_null')
        # pm.xform(tmp_aim_null, ws=True, matrix=matrix)
        # pm.parent(tmp_aim_null, anim_null)
        # tmp_aim_null.ty.set(5)
        # pm.parent(tmp_aim_null, world=True)
        # pm.aimConstraint(tmp_aim_null, anim_null,
        #         o=(0, 0, 0), w=1,
        #         aimVector=(0, 1, 0),
        #         upVector=(1, 0, 0),
        #         worldUpType='object',
        #         worldUpObject=center_item)
        length_attr = add_attr(anim, MayaAttributeType.DOUBLE, 'length',
                               min_value=0, dv=1.0)
        width_attr = add_attr(anim, MayaAttributeType.DOUBLE, 'width',
                              min_value=0, dv=1.0)

        length_mdl = dg_node(MayaDgType.MULT_DOUBLE_LINEAR,f'{anim}_length')
        width_mdl = dg_node(MayaDgType.MULT_DOUBLE_LINEAR, f'{anim}_width')

        length_attr.connect(length_mdl.input1)
        width_attr.connect(width_mdl.input1)

        global_length_attr.connect(length_mdl.input2)
        global_width_attr.connect(width_mdl.input2)

        length_mdl.output.connect(anim.sy)
        width_mdl.output.connect(anim.sx)
        width_mdl.output.connect(anim.sz)
