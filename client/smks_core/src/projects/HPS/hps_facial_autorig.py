from __future__ import annotations

from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya
from smks_core.src.maya.core.decorators import undoable

# Core - Pymel
from smks_core.src.pymel.core.utils import create_controller
from smks_core.src.pymel.core.autorig import AbstractAutorig
from smks_core.src.pymel.core._old_guide_utils import (guide_items,
                                                       unguide_items)

# Core - Projects
from smks_core.src.projects.HPS.hps_lib import get
from smks_core.src.projects.HPS.hps_tools import create_joint, get_scale_factor


LINE = '-' * 80


class HpsFacialAutoRig(AbstractAutorig):

    #  __  ___      ___    __            ___ ___       __   __   __
    # /__`  |   /\   |  | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # .__/  |  /~~\  |  | \__,     |  | |___  |  |  | \__/ |__/ .__/
    @staticmethod
    def _get_roll_jnts(root):
        all_jnts = cmds.listRelatives(root, ad=True, type='joint')
        roll_pattern = get('roll_pattern')
        all_rolls = cmds.ls(roll_pattern)
        roll_jnts = [_ for _ in all_rolls if _ in all_jnts]
        LOGGER.info('roll_jnts: {}'.format(roll_jnts))
        return roll_jnts

    @staticmethod
    def _get_side_axis(side, axis):
        sign = -1 if 'Right' in side else 1
        return [_ * sign for _ in axis]

    #          ___
    # | |\ | |  |
    # | | \| |  |
    def __init__(self):
        super(HpsFacialAutoRig, self).__init__()
        self.version = self._get_version()
        LOGGER.info('{} version: {}'.format(self.file_name, self.version))

        # Initialize attributes
        # Project attributes
        self.sides = get('sides')
        self.primary_axis = get('primary_axis')
        self.secondary_axis = get('secondary_axis')
        self.world_up = get('world_up')

        # Empty attributes
        self.eye_jnts = {}
        self.end_jnts = {}
        self.guides = {}
        self.guide_ups = {}

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    @property
    def file_path(self):
        return __file__

    @property
    def file_name(self):
        return __name__.split('.')[-1]

    def _create_joints(self):
        radius = 1.0
        for side in self.sides:
            sign = 1 if 'Left' in side else -1
            eye_jnt = create_joint('{}Eye'.format(side))
            end_jnt = create_joint('{}Eye_end'.format(side))
            end_jnt = cmds.parent(end_jnt, eye_jnt)[0]
            cmds.setAttr('{}.radius'.format(end_jnt), radius * .5)
            self.eye_jnts[side] = eye_jnt
            self.end_jnts[side] = end_jnt

            for jnt in eye_jnt, end_jnt:
                cmds.setAttr('{}.tx'.format(jnt), sign * 1)

    def _create_joint_guides(self):
        for side in self.sides:
            eye_jnt = self.eye_jnts.get(side)
            end_jnt = self.end_jnts.get(side)
            aim_axis = self._get_side_axis(side, self.primary_axis)
            LOGGER.info('aim_axis: {}'.format(aim_axis))

            up_axis = self._get_side_axis(side, self.secondary_axis)
            LOGGER.info('up_axis: {}'.format(up_axis))

            side_guides, side_guide_ups = guide_items([eye_jnt, end_jnt],
                                                      aim_axis=aim_axis,
                                                      up_axis=up_axis)

            end_guide = side_guides.get(end_jnt)
            guide_up = side_guide_ups.get(eye_jnt)
            cmds.setAttr('{}.t'.format(end_guide), *self.secondary_axis)
            cmds.setAttr('{}.t'.format(guide_up), *self.world_up)

            self.guides[side] = side_guides
            self.guide_ups[side] = side_guide_ups

    def _rig_eyes(self):
        for side in self.sides:
            eye_jnt = self.eye_jnts.get(side)
            end_jnt = self.end_jnts.get(side)
            if not eye_jnt:
                raise RuntimeError('Cannot rig before creating eye_jnt')
            if not end_jnt:
                raise RuntimeError('Cannot rig before creating end_jnt')
            if not cmds.objExists(end_jnt):
                raise RuntimeError(
                    'Registered eye_jnt {} does not exist'.format(eye_jnt))
            if not cmds.objExists(end_jnt):
                raise RuntimeError(
                    'Registered end_jnt {} does not exist'.format(end_jnt))
            # Remove guides constraint
            unguide_items([eye_jnt, end_jnt], aim_axis=self.primary_axis,
                          up_axis=self.secondary_axis)

            # Create controller
            aim_axis = self._get_side_axis(side, self.primary_axis)
            scale_factor = get_scale_factor(eye_jnt)
            aim_anim = create_controller('Circle', name=eye_jnt,
                                         suffix='anim', direction=aim_axis,
                                         scale=(scale_factor,) * 3)
            up_null = cmds.createNode('transform', name='{}_up'.format(eye_jnt))
            position = cmds.xform(eye_jnt, q=True, ws=True, t=True)
            position = [
                position[0], position[1] + scale_factor * 4, position[2]]
            cmds.xform(up_null, ws=True, t=position)

            cmds.aimConstraint(aim_anim, eye_jnt, o=(0, 0, 0), w=1,
                             aimVector=(0, 0, -1), upVector=(0, 1, 0),
                             worldUpType='object', worldUpObject=up_null)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    @undoable
    def initialize(self):
        self.progress = self._init_progress()
        try:
            # Create joints
            self.progress = self._start_step(
                self._create_joints, len(self.sides))
            self._create_joints()

            # Guide joints
            self.progress = self._start_step(
                self._create_joint_guides, len(self.sides))
            self._create_joint_guides()
        except Exception:
            self._end_progress()
            raise
        self._end_progress()

    @staticmethod
    def match_guides(src_guide, dest_guide):
        LOGGER.info('Matching guides: {} -> {}'.format(src_guide, dest_guide))
        src_position = cmds.xform(src_guide, q=True, ws=True, t=True)
        dest_position = (
            -1 * src_position[0], src_position[1], src_position[2])
        cmds.xform(dest_guide, ws=True, t=dest_position)

    @undoable
    def match_side(self, src, dest):

        LOGGER.info('src: {}'.format(src))
        LOGGER.info('dest: {}'.format(dest))

        for guide_type in (self.guides, self.guide_ups):
            src_guides = guide_type.get(src)
            LOGGER.info('{}src_guides: {}'.format(SPACE, src_guides))

            dest_guides = guide_type.get(dest)
            LOGGER.info('{}dest_guides: {}'.format(SPACE, dest_guides))

            for jnt_type in (self.eye_jnts, self.end_jnts):
                src_jnt = jnt_type.get(src)
                LOGGER.info('{}src_jnt: {}'.format(SPACE * 2, src_jnt))

                src_guide = src_guides.get(src_jnt)
                LOGGER.info('{}src_guide: {}'.format(SPACE * 3, src_guide))

                dest_jnt = jnt_type.get(dest)
                LOGGER.info('{}dest_jnt: {}'.format(SPACE * 2, dest_jnt))

                dest_guide = dest_guides.get(dest_jnt)
                LOGGER.info('{}dest_guide: {}'.format(SPACE * 3, dest_guide))

                self.match_guides(src_guide, dest_guide)

    @undoable
    def autorig(self):
        self.progress = self._init_progress()
        try:
            # Rig Eyes
            self.progress = self._start_step(
                self._rig_eyes, len(self.sides))
            self._rig_eyes()
        except Exception:
            self._end_progress()
            raise
        self._end_progress()
