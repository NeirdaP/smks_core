from __future__ import annotations

import sys

# Maya
from maya import cmds

from smks_core.src.pipe.kabaret.common import get_scene_info
from smks_core.src.pipe.kabaret.organ.bksn import add_to_BKSN
from smks_core.src.projects.BrawlStars.patches import (lamp_patch,
                                                       resize_character)
# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya
from smks_core.src.maya.core.animation.utils import remove_all_anim_curves

# Core - Pymel
from smks_core.src.pymel.core.utils import create_controller
from smks_core.src.projects.BrawlStars import patches


#  _                                  ____       _   _   _
# | |    ___   __ _  __ _  ___ _ __  / ___|  ___| |_| |_(_)_ __   __ _ ___
# | |   / _ \ / _` |/ _` |/ _ \ '__| \___ \ / _ \ __| __| | '_ \ / _` / __|
# | |__| (_) | (_| | (_| |  __/ |     ___) |  __/ |_| |_| | | | | (_| \__ \
# |_____\___/ \__, |\__, |\___|_|    |____/ \___|\__|\__|_|_| |_|\__, |___/
#             |___/ |___/                                        |___/
logger = LOGGER.getLogger('HOOK')
handler = LOGGER.StreamHandler(sys.stdout)
formatter = LOGGER.Formatter('[HOOK] [%(levelname)s] -> %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)
logger.setLevel(LOGGER.INFO)


#   ____                 ____            _       _
#  / ___|___  _ __ ___  / ___|  ___ _ __(_)_ __ | |_
# | |   / _ \| '__/ _ \ \___ \ / __| '__| | '_ \| __|
# | |__| (_) | | |  __/  ___) | (__| |  | | |_) | |_
#  \____\___/|_|  \___| |____/ \___|_|  |_| .__/ \__|
#                                         |_|
logger.info('Start...')
asset = get_scene_info('asset')
logger.info('Asset is: {}'.format(asset))
if get_scene_info('asset_type') == 'CHARS':

    remove_all_anim_curves()

    if asset == 'Bot':
        LOGGER.info("Ignoring Character exception 'Bot'.")
    elif asset == 'Lamp':
        LOGGER.info("Applying lamp_patch...")
        lamp_patch()
        resize_character()
    else:
        facial_exceptions = (
            'Spike',
            'Barley',
            'Tara',
            'Bull',
            'Crow',
        )

        if asset not in facial_exceptions:
            LOGGER.info("Asset is not in facial exception list...")

            face_squash_null = 'face_squash_null'

            if cmds.objExists(face_squash_null):

                patches.squash_scale_patch()

            scale_null = patches.insert_child_null(
                'face_anim_root', 'face_anim_scale_null')
            cmds.scaleConstraint('head', scale_null)

            # add look at controller

            pupil_null = 'pupil%s_anim_null'

            bounding_box = cmds.exactWorldBoundingBox(pupil_null%'L', pupil_null%'R')
            distance = abs(bounding_box[0]-bounding_box[3])

            pupils_anim = create_controller(
              'Eyes', name='pupils', suffix='', direction='z',
              scale=(0.8*distance,0.8*distance,0.8*distance)).name()

            cls = cmds.cluster(pupils_anim)
            cmds.xform(cls, ro=(90,0,90))
            cmds.delete(pupils_anim, ch=1)
            cmds.setAttr(pupils_anim + '.ove', 1)
            cmds.setAttr(pupils_anim + '.ovc', 22)
            cmds.delete(cmds.pointConstraint(pupil_null%'L', pupil_null%'R', pupils_anim))

            # create offset

            off = cmds.group(n = pupils_anim + '_null' , em=1, w=1)
            obj_parent = cmds.listRelatives(pupils_anim, p=1)
            cmds.matchTransform(off, pupils_anim)
            cmds.parent(pupils_anim, off)
            cmds.xform(pupils_anim, t=(0, 0, 0), ro=(0,0,0), s=(1,1,1))
            cmds.parent(off, 'eyes_anim')

            for side in ('L', 'R'):

                cmds.parentConstraint(pupils_anim, pupil_null%side, mo=1)


        # rotate orders
        jnt_rotate_order_exeption = ('Pam')
        ro_dict = {'xyz' : 0, 'yzx': 1, 'zxy' : 2, 'xzy' : 3, 'yxz' : 4, 'zyx' : 5}

        side_xzy_ctrl_list = ['%s_wrist_fk','%s_elbow_fk', '%s_clavicle', '%s_arm', '%s_leg', '%s_upperLeg_fk', '%s_lowerLeg_fk', '%s_ankle_fk', '%s_toes_fk']

        side_xzy_jnt_list = [['%s_wrist_s', 'wrist_%s', 'wrist_%s_fk', 'wrist_%s_ik'], ['%s_elbow_s', 'lowerArm_%s', 'lowerArm_%s_fk', 'lowerArm_%s_ik'],
                            ['%s_clavicle_s', 'clavicle_%s'], [], [],
                            ['%s_upperLeg_s', 'upperLeg_%s', 'upperLeg_%s_fk', 'upperLeg_%s_ik'], ['%s_lowerLeg_s', 'lowerLeg_%s', 'lowerLeg_%s_fk', 'lowerLeg_%s_ik'],
                            ['%s_ankle_s', 'ankle_%s', 'ankle_%s_fk', 'ankle_%s_ik'], ['%s_toes_s', 'toes_%s', 'toes_%s_fk', 'toes_%s_ik']]

        xzy_ctrl_list = ['head', 'neck', 'chest', 'torso', 'hips']
        xzy_jnt_list = [['head_s'], ['neck_s', 'neck_guide'], ['chest_s', 'spine_04_guide'], [], ['hips_s', 'hips_guide']]

        side_yzx_ctrl_list = ['%s_shoulder_fk']
        side_yzx_jnt_list = [['%s_shoulder_s', 'upperArm_%s', 'upperArm_%s_fk', 'upperArm_%s_ik']]

        for side in ['L', 'R']:

            for ctrl_list, jnt_lists, ro in zip((side_xzy_ctrl_list, side_yzx_ctrl_list), (side_xzy_jnt_list, side_yzx_jnt_list), ('xzy', 'yzx')):
                for ctrl, jnt_list in zip(ctrl_list, jnt_lists):
                    cmds.setAttr('%s.ro'%(ctrl%side), e=1, cb=1, k=0)
                    cmds.setAttr('%s.ro'%(ctrl%side), ro_dict[ro])
                    if jnt_list:
                        for jnt in jnt_list:
                            jnt_name = jnt%side
                            if cmds.objExists(jnt_name):

                                cmds.connectAttr('%s.ro'%(ctrl%side), '%s.ro'%(jnt_name))

        for ctrl, jnts in zip(xzy_ctrl_list, xzy_jnt_list):
            cmds.setAttr('%s.ro'%(ctrl), e=1, k=1)
            cmds.setAttr('%s.ro'%(ctrl), ro_dict['xzy'])

            if jnts:
                for jnt in jnts:
                    if cmds.objExists(jnt):
                        cmds.connectAttr('%s.ro'%(ctrl), '%s.ro'%(jnt))

        patches.resize_character()

        if asset not in facial_exceptions:
            # Add locator shape to baking_proxy item
            logger.info('Looking for baking_proxy...')
            baking_proxies = cmds.ls('cgfxShader_baking_proxy', type='transform')
            if not baking_proxies:
                raise RuntimeError('No baking_proxy item could be found')
            elif len(baking_proxies) > 1:
                raise RuntimeError(
                    'More than 1 baking_proxy has been found ({})'.format(
                        baking_proxies))
            baking_proxy = baking_proxies[0]
            logger.info('baking_proxy: {}'.format(baking_proxy))
            logger.info('Adding locator shape to baking_proxy...')
            locator_shape = cmds.createNode('locator', p=baking_proxy)

            # Update BKSN
            logger.info(
                'Updating BKSN with stickerFace locators and baking_proxy...')
            add_to_BKSN([
                baking_proxy,
                'face_center_loc',
                'face_front_loc',
                'face_up_loc'])

        for side in 'LR':
            attr = '{}_upperLeg_fk.space'.format(side)
            if cmds.objExists(attr):
                cmds.setAttr(attr, 2)

if asset == 'Hand':
    cmds.setAttr('c_position_anim.globalScale', 10)

# Remove Animation Curves
logger.info('Removing all animation curves frm the scene...')

logger.info('End.')
