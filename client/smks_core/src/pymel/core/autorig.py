from __future__ import annotations

# Standard Libraries
import os
import datetime

# Pymel
import pymel.core as pm

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER, SPACE
from smks_core.src.smks_utils.maths import Vector3

# Core - Maya
from smks_core.src.maya.core.nodes.dag.shapes.nurbs_curves.presets import (
    ShapePreset)
from smks_core.src.maya.core.nodes.constraints.tools.pymel import (
    matrix_constraint)
from smks_core.src.maya.core.nodes.dag.transforms.enums import (
    JointDisplayModes)
from .nodes.dag.xforms.joints import set_draw_style
from smks_core.src.maya.core.nodes.xforms.local_rotation_axes import (
    hide_items_local_axes)
from smks_core.src.maya.core.nodes.naming.namespaces import get_namespace

from .nodes.utils import get_suffix_items, lock_items

# Core - Projects
from smks_core.src.projects.HPS import (hps_display, hps_lib, hps_rigging,
                                        hps_tools)

# Local Relative Imports
from .utils import add_constraint_switch, create_controller


LINE = '-' * 80


class AbstractAutorig:
    #  __  ___      ___    __            ___ ___       __   __   __
    # /__`  |   /\   |  | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # .__/  |  /~~\  |  | \__,     |  | |___  |  |  | \__/ |__/ .__/
    @staticmethod
    def _reset_progress(status, max_value):
        LOGGER.info(status)
        progress = 0
        pm.progressWindow(
            edit=True, progress=progress, status=status,
            maxValue=max_value)
        return progress

    @staticmethod
    def _end_progress():
        pm.progressWindow(endProgress=1)

    #  __             __   __            ___ ___       __   __   __
    # /  ` |     /\  /__` /__`     |\/| |__   |  |__| /  \ |  \ /__`
    # \__, |___ /~~\ .__/ .__/     |  | |___  |  |  | \__/ |__/ .__/
    @classmethod
    def _print_children(cls, children_dict, offset=0):
        for item, children_data in children_dict.items():
            print('{}{}'.format('  ' * offset, item))
            if children_data:
                cls._print_children(children_data, offset + 1)

    def _break_connections(self, jnt_dict):
        LOGGER.debug('Breaking connections...')
        for jnt, children_dict in jnt_dict.items():
            self.progress += 1
            pm.progressWindow(
                edit=True,
                progress=self.progress,
                status='Breaking Connections {}/{}... ({})'.format(
                    self.progress, len(self.items), jnt))
            hps_tools.break_input_connections(jnt)
            if children_dict:
                self._break_connections(children_dict)

    @classmethod
    def _start_step(cls, func, max_progress):
        name_parts = func.__name__.split('_')
        if not name_parts[0]:
            del name_parts[0]
        action_name = name_parts[0]
        if action_name.endswith('e'):
            action_name = action_name[:-1]
        name_parts[0] = '{}ing'.format(action_name)
        nice_name_parts = [_.capitalize() for _ in name_parts]
        nice_name_parts.append('...')
        status = ' '.join(nice_name_parts)
        return cls._reset_progress(status, max_progress)

    #          ___
    # | |\ | |  |
    # | | \| |  |
    def __init__(self):
        self.version = self._get_version()
        if __name__ == '__main__':
            LOGGER.info('{} version: {}'.format(self.file_name, self.version))
        self.asset_name = None

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    @property
    def file_path(self):
        return __file__

    @property
    def file_name(self):
        return __name__.split('.')[-1]

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _init_progress(self):
        progress = 0
        pm.progressWindow(
            title=self.file_name.capitalize(),
            progress=progress, isInterruptable=True, maxValue=100)
        return progress

    def _get_save_timestamp(self):
        timestamp = os.path.getmtime(self.file_path)
        LOGGER.debug('timestamp: {}'.format(timestamp))
        return timestamp

    def _get_version(self):
        date_time = datetime.datetime.fromtimestamp(
            self._get_save_timestamp()).isoformat()
        LOGGER.debug('date_time: {}'.format(date_time))

        day, hour = date_time.split('T')
        nice_hour = hour.split('.')[0]
        nice_date = '_'.join([day, nice_hour])
        LOGGER.debug('nice_date: {}'.format(nice_date))
        return nice_date


class AutoRig(AbstractAutorig):
    #          ___
    # | |\ | |  |
    # | | \| |  |
    def __init__(self, root):
        super().__init__()
        self._root = root
        #
        # self.root = hps_tools.get_short_name(self._root)
        self.root = pm.PyNode(root)
        self.namespace = get_namespace(self.root)

        self.sides = hps_lib.get('sides')
        self.arm_limbs = hps_lib.get('arm_limbs')
        self.leg_limbs = hps_lib.get('leg_limbs')
        self.foot_limbs = hps_lib.get('foot_limbs')
        self.orient_limbs = hps_lib.get('orient_limbs')
        self.asset_name = hps_tools.get_asset_name()
        self.asset_root = 'root'

        self.primary_axis = hps_lib.get('primary_axis')
        self.secondary_axis = hps_lib.get('secondary_axis')
        self.world_up = hps_lib.get('world_up')

        self.anim_grp = hps_tools.get_system_grp('anim_grp')
        self.setup_grp = hps_tools.get_system_grp('setup_grp')

        self.version = self._get_version()
        if __name__ == '__main__':
            LOGGER.info('{} version: {}'.format(self.file_name, self.version))

        self.arm = self.arm_limbs[0]
        self.hand = self.arm_limbs[2]

        self.leg = self.leg_limbs[1]
        self.foot = self.leg_limbs[2]

        self.base_jnts_with_ik = self._get_base_jnts_with_ik()
        LOGGER.info('self.base_jnts_with_ik: {}'.format(
            self.base_jnts_with_ik))

        self._items = []
        self.anims = {}
        self.anim_nulls = {}
        self.ik_jnts = {}
        self.jnts = []
        self.ik_anims = []
        self.ik_switch_attrs = {}
        self.fk_pvs = {}
        self.ik_pvs = {}
        self.ik_fingers_jnts = {}
        self.anim_grps = {}

        self.progress = 0

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    @property
    def children(self):
        return {self.root: self._get_children_dict(self.root)}

    @property
    def items(self):
        if not self._items:
            self._items = [self.root, ]
            self._get_children_dict(self.root)
        return self._items

    @property
    def orient_switch_items(self):
        orient_switch_items = []
        LOGGER.debug('orient_limbs:')
        for orient_limb in self.orient_limbs:
            LOGGER.debug('{}- {}'.format(SPACE, orient_limb))
            limb = '{}{}'.format(self.namespace, orient_limb)
            LOGGER.debug('{}limb: {}'.format(SPACE * 2, limb))
            if pm.ls(limb, type='joint'):
                orient_switch_items.append(limb)
            else:
                for side in self.sides:
                    sided_limb = '{}{}'.format(side, limb)
                    if pm.ls(sided_limb, type='joint'):
                        orient_switch_items.append(sided_limb)

        LOGGER.debug('orient_switch_items:')
        for item in orient_switch_items:
            LOGGER.debug('{}- {}'.format(SPACE, item))
        return orient_switch_items

    @property
    def items_to_clean(self):
        return {
            self.setup_grp.name(): (
                self.anim_outputs.get(self.root.name()),
                'world_parent_grp'
            ),
            self.anim_grp.name(): (self.anim_input_nulls.get(self.roo.name())),
            self.asset_root.name(): (self.inputs.get(self.root.name())),
        }

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _get_children_dict(self, item):
        item = pm.PyNode(item)
        if item not in self._items:
            self.items.append(item)
            # Detect Hips joint
            if item.endswith('Hips'):
                self.hips = item
        children_dict = {}
        # children = cmds.listRelatives(item, c=True, type='transform')
        children = item.getChildren(type='transform')
        if children:
            for child in children:
                children_dict[child.name()] = self._get_children_dict(
                    child.name())
                LOGGER.debug('children_dict[child.name()]: {}'.format(
                    children_dict[child.name()]))
        return children_dict

    def _get_limb_ik_jnt(self, limb):
        hand_jnts = pm.ls(limb, type='joint')
        if len(hand_jnts) == 1:
            hand_jnt = hand_jnts[0]
            limb_ik_jnt = pm.PyNode(self.ik_jnts.get(hand_jnt.name()))
        else:
            raise RuntimeError(
                'More than one item matches limbs name {}'.format(limb))
        return limb_ik_jnt

    def _get_base_jnts_with_ik(self):
        base_jnts_with_ik = []
        for side in self.sides:
            LOGGER.debug('{}- {}'.format(SPACE, side))
            for limbs in (self.arm_limbs, self.leg_limbs, self.foot_limbs):
                LOGGER.debug('{}limbs: {}'.format(SPACE * 2, limbs))
                sided_limbs = [
                    '{}{}{}'.format(self.namespace, side, _) for _ in limbs]

                base_jnts = pm.ls(sided_limbs, type='joint')
                LOGGER.debug('{}base_jnts: {}'.format(SPACE * 3, base_jnts))
                base_jnts_with_ik += base_jnts
        return base_jnts_with_ik

    def _rig_fk(self, jnt_dict):
        for jnt, children_dict in jnt_dict.items():
            if jnt.name() in self.roll_jnts:
                LOGGER.debug('{}Skipping roll_jnt {}'.format(SPACE, jnt))
                continue
            LOGGER.debug('{}{}'.format(SPACE, LINE))
            LOGGER.debug('{}Rigging {}'.format(SPACE, jnt))

            self.progress += 1
            pm.progressWindow(
                edit=True, progress=self.progress,
                status='Rigging item {}/{}... ({})'.format(
                    self.progress, len(self.items), jnt))
            self.jnts.append(jnt)

            # break_input_connections(jnt)
            scale_factor = hps_tools.get_scale_factor(jnt)

            # Create new items for each joint in the hierarchy
            input_jnt = hps_tools.create_joint(hps_tools.get_input_name(jnt))
            anim_input_null = hps_tools.create_joint(
                hps_tools.get_anim_input_null_name(jnt))
            anim_null = hps_tools.create_joint(
                hps_tools.get_anim_null_name(jnt))
            anim_output = hps_tools.create_joint(
                hps_tools.get_anim_output_name(jnt))

            ik_jnt = None
            ik_fingers_jnt = None
            LOGGER.debug('{}Looking if {} is one of the ik_jnts...'.format(
                SPACE * 2, jnt))
            if jnt.name() in self.base_jnts_with_ik:
                LOGGER.debug(
                    '{}{} is one of the ik_jnts. Creating ik_jnt...'.format(
                        SPACE * 3, jnt))
                ik_jnt = hps_tools.create_joint(hps_tools.get_ik_name(jnt))
                if jnt.endswith(self.hand):
                    ik_fingers_jnt = hps_tools.create_joint(
                        hps_tools.get_ik_name(
                            jnt.replace(self.hand, 'Fingers')))
                    LOGGER.debug(
                        '{}ik_fingers_jnt: {}'.format(
                            SPACE * 4, ik_fingers_jnt))
                LOGGER.debug('{}ik_jnt: {}'.format(SPACE * 4, ik_jnt))

            anim = create_controller(core_name=jnt,
                                     shape_preset=ShapePreset.CIRCLE,
                                     shape_direction=self.primary_axis,
                                     scale=Vector3(scale_factor,
                                                   scale_factor,
                                                   scale_factor))

            # anim = cmds.parent(anim, anim_null)[0]
            pm.parent(anim, anim_null)
            # anim_null = cmds.parent(anim_null, anim_input_null)[0]
            pm.parent(anim_null, anim_input_null)
            LOGGER.debug('{}input_jnt: {}'.format(SPACE * 2, input_jnt))
            LOGGER.debug('{}anim_input_null: {}'.format(
                SPACE * 2, anim_input_null))
            LOGGER.debug('{}anim_null: {}'.format(SPACE * 2, anim_null))
            LOGGER.debug('{}anim: {}'.format(SPACE * 2, anim))
            LOGGER.debug('{}anim_output: {}'.format(SPACE * 2, anim_output))
            LOGGER.debug('{}ik_jnt: {}'.format(SPACE * 2, ik_jnt))

            if jnt.name() != self.root.name():
                # parent input_jnt like jnt
                input_jnt = hps_tools.parent_like_jnt(
                    input_jnt, jnt, hps_tools.get_input_name)
                anim_input_null = hps_tools.parent_like_jnt(
                    anim_input_null, jnt, hps_tools.get_anim_name)
                anim_output = hps_tools.parent_like_jnt(
                    anim_output, jnt, hps_tools.get_anim_output_name)
                if ik_jnt:
                    ik_jnt = hps_tools.parent_like_jnt(
                        ik_jnt, jnt, hps_tools.get_ik_name,
                        alt_callback=hps_tools.get_anim_output_name)

            # place input_jnt like jnt
            for item in (input_jnt, anim_input_null, anim_output):
                hps_tools.place_like_jnt(item, jnt)
            if ik_jnt:
                hps_tools.place_like_jnt(ik_jnt, jnt)
                hps_tools.mimic_radius(ik_jnt, jnt)
                if ik_fingers_jnt:
                    hps_tools.place_like_jnt(ik_fingers_jnt, jnt)
                    anim_grp = hps_tools.get_system_grp(
                        '{}_anim_grp'.format(jnt))
                    self.anim_grps[jnt.name()] = anim_grp.name()
                    # ik_fingers_jnt = cmds.parent(ik_fingers_jnt, anim_grp)[0]
                    pm.parent(ik_fingers_jnt, anim_grp)

            # connect attributes
            pm.parentConstraint(anim, anim_output)
            pm.scaleConstraint(anim, anim_output)
            hps_tools.connect_items(
                input_jnt, anim_input_null, anim_output, jnt)
            if ik_jnt:
                LOGGER.debug('{}Rigging ik_fk_blend...'.format(SPACE * 2))
                self.ik_switch_attrs[jnt.name()] = hps_rigging.ik_fk_blend(
                    ik_jnt, anim_output, jnt).name()

            # Add orient and scale Constraint Switch for FK Controllers
            LOGGER.debug(
                'Looking if jnt {} is in self.orient_switch_items {}...'
                .format(jnt, self.orient_switch_items))
            if jnt.name() in self.orient_switch_items:
                LOGGER.debug('{}Adding orient switch...'.format(SPACE * 2))
                base_ancestors = hps_tools.get_all_ancestors(jnt)
                leader_items = [
                    pm.PyNode(self.anims.get(_.name(), 'World'))
                    for _ in base_ancestors]
                LOGGER.debug('{}leader_items:'.format(SPACE * 2))
                for item in leader_items:
                    LOGGER.debug('{}- {}'.format(SPACE * 3, item))
                add_constraint_switch(constraint_types=['orient', 'scale'],
                                      leader_items=leader_items,
                                      constrained_items=[anim_null, ],
                                      control_object=anim,
                                      default_leader_index=0,
                                      maintain_offset=True)
                if not pm.objExists('world_parent_grp'):
                    raise RuntimeError('world_parent_grp does not exist.')

            self.inputs[jnt.name()] = input_jnt.name()
            self.anim_input_nulls[jnt.name()] = anim_input_null.name()
            self.anim_nulls[jnt.name()] = anim_null.name()
            self.anims[jnt.name()] = anim.name()
            self.anim_outputs[jnt.name()] = anim_output.name()
            if ik_jnt:
                self.ik_jnts[jnt.name()] = ik_jnt.name()
                if ik_fingers_jnt:
                    self.ik_fingers_jnts[jnt.name()] = ik_fingers_jnt.name()

            if children_dict:
                self._rig_fk(children_dict)

    def _rig_ik(self):
        self.progress = 0
        for side in self.sides:
            LOGGER.debug('{}- {}'.format(SPACE, side))
            for limbs in (self.arm_limbs, self.leg_limbs):
                self.progress += 1
                pm.progressWindow(
                    edit=True,
                    progress=self.progress,
                    status='Rigging IK item {}'.format(
                        self.progress))
                LOGGER.debug('{}limbs: {}'.format(SPACE * 2, limbs))
                sided_limbs = ['{}{}'.format(side, _) for _ in limbs]

                base_jnts = pm.ls(sided_limbs, type='joint')
                if not base_jnts:
                    continue
                LOGGER.debug('{}self.ik_jnts: {}'.format(
                    SPACE * 2, self.ik_jnts))
                LOGGER.debug('{}Looking for ik_jnts...'.format(SPACE * 2))
                ik_jnts = []
                LOGGER.debug('{}base_jnts:'.format(SPACE * 3))
                for jnt_name in base_jnts:
                    LOGGER.debug('{}- {} ({})'.format(
                        SPACE * 4, jnt_name, type(jnt_name)))
                    ik_jnt = self.ik_jnts.get(jnt_name.name())
                    LOGGER.debug('{}ik_jnt: {} ({})'.format(
                        SPACE * 5, ik_jnt, type(ik_jnt)))
                    ik_jnt = pm.PyNode(ik_jnt)
                    LOGGER.debug('{}ik_jnt: {} ({})'.format(
                        SPACE * 5, ik_jnt, type(ik_jnt)))
                    ik_jnts.append(ik_jnt)
                # ik_jnts = [pm.PyNode(self.ik_jnts.get(_)) for _ in base_jnts]
                anim_outputs = [
                    pm.PyNode(self.anim_outputs.get(_.name()))
                    for _ in base_jnts]
                LOGGER.debug('{}limbs:'.format(SPACE * 2))
                for limb in limbs:
                    LOGGER.debug('{}- {}'.format(SPACE * 3, limb))
                    if limb in (self.arm, self.leg):
                        sided_limb = '{}{}'.format(side, limb)
                        fk_pv = hps_rigging.create_fk_pv(
                            anim_outputs, sided_limb)
                        self.fk_pvs[sided_limb] = fk_pv.name()
                        anim_grp = hps_tools.get_system_grp(
                            '{}_anim_grp'.format(sided_limb))
                        ik_pv = hps_rigging.create_ik_pv(fk_pv, anim_grp)
                        self.ik_pvs[sided_limb] = ik_pv.name()
                        self.anim_grps[sided_limb] = anim_grp.name()

                # parent_jnt = cmds.listRelatives(base_jnts[0], p=True)[0]
                parent_jnt = base_jnts[0].getParent()
                parent_anim = pm.PyNode(self.anims.get(parent_jnt.name()))
                LOGGER.debug('{}parent_anim: {}'.format(
                    SPACE * 3, parent_anim))
                if self.foot in limbs:
                    foot_sided_limbs = [
                        '{}{}'.format(side, _) for _ in self.foot_limbs]
                    foot_base_jnts = pm.ls(foot_sided_limbs, type='joint')
                    for foot_base_jnt in foot_base_jnts:
                        if foot_base_jnt not in base_jnts:
                            base_jnts.append(foot_base_jnt)
                LOGGER.debug('self.ik_switch_attrs: {}'.format(
                    self.ik_switch_attrs))
                LOGGER.debug('base_jnts: {}'.format(base_jnts))
                switch_dest_attrs = [
                    self.ik_switch_attrs[_.name()] for _ in base_jnts]

                LOGGER.debug('{}switch_dest_attrs:'.format(SPACE * 3))
                for attr in switch_dest_attrs:
                    LOGGER.debug('{}- {}'.format(SPACE * 4, attr))

                switch_attr = hps_rigging.create_ik_switch(
                    side, parent_anim, switch_dest_attrs)

                if self.foot in limbs:
                    # cmds.setAttr(switch_attr, 10)
                    switch_attr.set(10)

                LOGGER.debug('{}ik_jnts:'.format(SPACE * 3))
                for base_jnt, ik_jnt in zip(base_jnts, ik_jnts):
                    LOGGER.debug(
                        '{}- base_jnt: {}'.format(SPACE * 3, base_jnt))
                    LOGGER.debug(
                        '{}ik_jnt: {}'.format(SPACE * 4, ik_jnt))

                ik_handle, anim = hps_rigging.rig_ik_chain(
                    ik_jnts, ik_pv, sided_limb)

                LOGGER.debug('{}ik_handle: {}'.format(SPACE * 4, ik_handle))
                LOGGER.debug('{}anim: {}'.format(SPACE * 4, anim))

                hand_ik_jnt = None
                foot_ik_jnts = None
                LOGGER.debug('{}sided_limbs:'.format(SPACE * 2))
                for limb in sided_limbs:
                    LOGGER.debug(
                        '{}- {} ({})'.format(SPACE * 3, limb, type(limb)))

                    if limb.endswith(self.hand):
                        hand_ik_jnt = self._get_limb_ik_jnt(limb)
                        LOGGER.debug('{}hand_ik_jnt: {}'.format(
                            SPACE * 2, hand_ik_jnt))

                        LOGGER.debug('{}Rigging Hand...'.format(SPACE * 2))
                        hps_rigging.rig_ik_hand(hand_ik_jnt, anim)

                    if limb.endswith(self.foot):
                        LOGGER.debug('{}side: {}'.format(SPACE * 2, side))
                        LOGGER.debug('{}limb: {}'.format(SPACE * 2, limb))
                        # pprint.pprint(self.ik_jnts)
                        foot_ik_jnts = [
                            pm.PyNode(
                                self.ik_jnts.get('{}{}'.format(side, limb)))
                            for limb in self.foot_limbs]
                        # foot_ik_jnt = self._get_limb_ik_jnt(limbs)
                        # LOGGER.debug('{}foot_ik_jnt: {}'.format(
                        #     SPACE * 2, foot_ik_jnt))
                        LOGGER.debug('{}foot_ik_jnts: {}'.format(
                            SPACE * 2, foot_ik_jnts))

                        LOGGER.debug('{}Rigging Foot...'.format(SPACE * 2))
                        hps_rigging.rig_ik_foot(foot_ik_jnts, ik_handle, anim)

                if hand_ik_jnt or foot_ik_jnts:
                    LOGGER.debug('{}Adding orient switch...'.format(
                        SPACE * 2))
                    base_ancestors = hps_tools.get_all_ancestors(base_jnts[0])

                    if base_ancestors:
                        leader_items = [
                            self.anims.get(_, 'World') for _ in base_ancestors]
                        LOGGER.debug('{}leader_items:'.format(SPACE * 2))

                        for item in leader_items:
                            LOGGER.debug('{}- {}'.format(SPACE * 3, item))
                        # anim_null = cmds.listRelatives(anim, p=True)[0]
                        anim_null = anim.getParent()
                        add_constraint_switch(
                                constraint_types=['parent', 'scale'],
                                leader_items=leader_items,
                                constrained_items=[anim_null, ],
                                control_object=anim,
                                default_leader_index=len(leader_items) - 2,
                                maintain_offset=True)

                        # Constrain Ik
                        # ik_pv_null = cmds.listRelatives(ik_pv, p=True)[0]
                        ik_pv_null = ik_pv.getParent()
                        leader_items.append(anim)
                        add_constraint_switch(
                                constraint_types=['parent', 'scale'],
                                leader_items=leader_items,
                                constrained_items=[ik_pv_null, ],
                                control_object=ik_pv,
                                default_leader_index=len(leader_items) - 1,
                                maintain_offset=True)

                self.ik_anims.append(anim)

    def _patch_fingers(self):
        for jnt, ik_fingers_jnt in self.ik_fingers_jnts.items():
            jnt = pm.PyNode(jnt)
            LOGGER.debug('{}jnt: {}'.format(SPACE, jnt))
            LOGGER.debug('{}ik_fingers_jnt: {}'.format(SPACE, ik_fingers_jnt))

            pm.parentConstraint(jnt, ik_fingers_jnt)

            anim = pm.PyNode(self.anims.get(jnt.name()))
            LOGGER.debug('{}anim: {}'.format(SPACE * 2, anim))
            # jnt_children = cmds.listRelatives(jnt, ad=True, type='joint')
            jnt_children = jnt.getChildren(ad=True, type='joint')

            LOGGER.debug('{}jnt_children: {}'.format(SPACE * 2, jnt_children))
            LOGGER.debug('{}Listing anim {} children...'.format(SPACE, anim))
            # anim_children = cmds.listRelatives(anim, c=True, type='transform')
            anim_children = anim.getChildren(type='transform')
            LOGGER.debug('{}anim_children: {}'.format(
                SPACE * 2, anim_children))
            # anim_children = cmds.parent(anim_children, ik_fingers_jnt)
            pm.parent(anim_children, ik_fingers_jnt)

            for child in jnt_children:
                child_anim = pm.PyNode(self.anims.get(child.name()))
                LOGGER.debug('{}Constraining child {} by anim {}...'.format(
                    SPACE * 3, child, child_anim))
                matrix_constraint(child_anim, child, chn=(1, 1, 1, 1), mo=True,
                                  suffix='matrix')

    def _set_display(self):
        for anims in (list(self.anims.values()), self.ik_anims,
                      list(self.ik_pvs.values())):
            LOGGER.debug(f'{SPACE}anims: {anims}')
            if not anims:
                continue
            for _ in anims:
                LOGGER.debug('{}_: {}'.format(SPACE * 2, _))
                hps_display.set_auto_color([_])

        rig_layer = hps_display.add_to_display_layer(
            [self.anim_grp], 'Rig', 17)
        mocap_layer = hps_display.add_to_display_layer(
            list(self.inputs.values()), 'Mocap', 13)
        # cmds.setAttr('{}.displayType'.format('Geo'), 2)
        geo_layer = pm.PyNode('Geo')
        geo_layer.displayType.set(2)

        for layer, v in (
                [rig_layer, True], ['Skin', False], [mocap_layer, False]):
            # cmds.setAttr('{}.v'.format(layer), v)
            layer.v.set(v)

    def _clean_outliner(self):
        for grp, items in self.items_to_clean.items():
            self.progress += 1
            pm.progressWindow(
                edit=True,
                progress=self.progress,
                status='Parenting item {}/{}'.format(
                    self.progress, len(self.items_to_clean)))

            pm.parent(items, hps_tools.get_system_grp(grp))

        # Lock items
        items_to_lock = get_suffix_items(['skin', 'grp', 'null', 'ik_handle'])
        hide_items_local_axes(items_to_lock)
        lock_items(items_to_lock)

        # Set Joint Draw Style to None
        set_draw_style(
            list(self.anim_input_nulls.values()) + list(self.anim_nulls.values()),
            JointDisplayModes.NONE)
        pm.select(clear=True)

    def _store_data(self, data_type, data, position='left'):
        root_anim = pm.PyNode(self.anims.get(str(self.root)))
        # hps_tools.store_text_data(root_anim, 'asset_name', self.asset_root)
        transform, node = pm.textCurves(name=data_type, object=True, text=data)
        transform = pm.PyNode(transform)
        # cmds.setAttr('{}.rx'.format(transform), -90)
        transform.rx.set(90)
        pm.parent(transform, root_anim)
        # root_anim_shape = pm.listRelatives(root_anim, s=True)
        bbox = pm.exactWorldBoundingBox(root_anim.getShapes())
        sizex, sizey, sizez = [bbox[i + 3] - bbox[i] for i in range(3)]
        margin = abs(sizez * .05)
        if position == 'left':
            pos = (
                bbox[0] + margin,
                bbox[1],
                bbox[5] - margin
            )
        elif position == 'right':
            pos = (
                (bbox[0] + (bbox[3] - bbox[0]) / 2) - margin,
                bbox[1],
                (bbox[5] - margin)
            )
        elif position == 'top':
            pos = (
                bbox[0] + margin,
                bbox[1],
                bbox[2] + margin
            )
        else:
            raise RuntimeError(
                "Wrong position: {}. Position should either be 'left', or "
                "'right'.".format(position))
        pm.xform(transform, ws=True, t=pos)

        t_bbox = pm.exactWorldBoundingBox(transform)
        t_sizex, t_sizey, t_sizez = [
            t_bbox[i + 3] - t_bbox[i] for i in range(3)]
        scale_ratio = .35 / (t_sizex / sizex)
        pm.xform(transform, ws=True, s=(scale_ratio,) * 3)

        # cmds.setAttr('{}.template'.format(transform), 1)
        transform.template.set(1)

    def _store_version(self):
        self._store_data(
            'version', '{} ver: {}'.format(self.file_name, self.version),
            position='top')

    def _store_asset_name(self):
        self._store_data('asset_name', self.asset_name, position='left')

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    # @decorators.undoable_break
    # def run(self):
    #     self._init_progress()
    #     try:

    #         # Break Previous Connections
    #         self._start_step(self._break_connections, len(self.items))
    #         self._break_connections(self.children)

    #         # FK
    #         self._start_step(self._rig_fk, len(self.items))
    #         self._rig_fk(self.children)

    #         # IK
    #         # self._start_step(self._rig_ik, len(self.sides) * 2)
    #         self._rig_ik()

    #         # Patch Pelvis
    #         self._start_step(self._patch_pelvis, 2)
    #         self._patch_pelvis()

    #         # Patch Fingers
    #         self._start_step(self._patch_fingers, 2)
    #         self._patch_fingers()

    #         # Display Settings
    #         self._start_step(self._set_display, len(self.sides) * 2)
    #         self._set_display()

    #         # Clean Outliner
    #         self._start_step(
    #             self._clean_outliner, len(self.items_to_clean) * 2)
    #         self._clean_outliner()

    #         self._start_step(self._override_arms_axes, len(self.sides))
    #         self._override_arms_axes()

    #         self._start_step(self._store_version, 1)
    #         self._store_version()

    #         self._start_step(self._store_asset_name, 1)
    #         self._store_asset_name()

    #         LOGGER.info('AutoRig performed successfully.')
    #     except Exception:
    #         self._end_progress()
    #         raise
    #     self._end_progress()
