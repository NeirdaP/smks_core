from smks_core.src.maya.core.nodes.dag.shapes.nurbs_curves.presets.enums import \
    ShapePreset
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER

import pymel.core as pm

from smks_core.src.maya.decorators import undoable_break
from smks_core.src.maya.core.nodes.xforms.joints.constants import JointDisplayModes
from smks_core.src.maya.core.nodes.xforms import (
    hide_items_local_axes)
from smks_core.src.maya.core.nodes.xforms.joints.joints import set_draw_style
from smks_core.src.pymel.core.autorig import AutoRig

from smks_core.src.pymel.core.utils import (add_nurbs_shape_to_item,
                                            create_preset_curve,
                                            add_constraint_switch,
                                            create_controller)
from smks_core.src.pymel.core.nodes.dag.xforms.utils import \
    get_distance_between_items
from smks_core.src.maya.core.nodes.xforms.utils import get_closest_axis
from smks_core.src.maya.rigging.utils import get_suffix_items, lock_items

from smks_core.src.projects.HPS.hps_display import (set_auto_color,
                                                    add_to_display_layer)
from smks_core.src.projects.HPS.hps_lib import get
from smks_core.src.projects.HPS.hps_rigging import ik_fk_blend
from smks_core.src.projects.HPS.hps_tools import (get_scale_factor,
                                                  create_joint, get_input_name,
                                                  get_anim_input_null_name,
                                                  get_anim_null_name,
                                                  get_anim_output_name,
                                                  get_ik_name, parent_like_jnt,
                                                  get_anim_name,
                                                  place_like_jnt, mimic_radius,
                                                  get_system_grp,
                                                  connect_items,
                                                  get_all_ancestors)
from smks_core.src.smks_utils.maths import Vector3

# from . import hps_tools, hps_rigging, hps_display, hps_lib
# from ...maya.decorators import undoable_break
# from ...maya.rigging.autorig import AutoRig
# from ...maya.rigging.utils import (create_controller, get_suffix_items,
#                                    lock_items)

LINE = '-' * 80


class HpsAutoRig(AutoRig):

    #  __  ___      ___    __            ___ ___       __   __   __
    # /__`  |   /\   |  | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # .__/  |  /~~\  |  | \__,     |  | |___  |  |  | \__/ |__/ .__/
    @staticmethod
    def _get_roll_jnts(root):
        all_jnts = pm.listRelatives(root, ad=True, type='joint')
        roll_pattern = get('roll_pattern')
        all_rolls = pm.ls(roll_pattern)
        roll_jnts = [_ for _ in all_rolls if _ in all_jnts]
        LOGGER.info('roll_jnts: {}'.format(roll_jnts))
        return roll_jnts

    #          ___
    # | |\ | |  |
    # | | \| |  |
    def __init__(self, root):
        super(HpsAutoRig, self).__init__(root)
        self.version = self._get_version()
        LOGGER.info('{} version: {}'.format(self.file_name, self.version))

        # self.asset_root = self.asset_name
        self.roll_jnts = self._get_roll_jnts(self.root)

        self.arm = self.arm_limbs[0]
        self.hand = self.arm_limbs[2]

        self.leg = self.leg_limbs[1]
        self.foot = self.leg_limbs[2]

        self.base_jnts_with_ik = self._get_base_jnts_with_ik()
        LOGGER.info('self.base_jnts_with_ik: {}'.format(
            self.base_jnts_with_ik))

        self.hips = ''
        self.roll_exceptions = ('Kneepad', )
        self.inputs = {}
        self.anim_outputs = {}
        self.anim_input_nulls = {}

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    @property
    def file_path(self):
        return __file__

    @property
    def file_name(self):
        return __name__.split('.')[-1]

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
    def items_to_clean(self):
        return {
            str(self.setup_grp): (
                self.anim_outputs.get(str(self.root)), 'world_parent_grp'),
            str(self.anim_grp): (self.anim_input_nulls.get(str(self.root))),
            str(self.asset_root): (self.inputs.get(str(self.root))),
        }

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _rig_roll(self):
        LOGGER.debug('roll_jnts:')
        for i, roll_jnt in enumerate(self.roll_jnts):
            self.progress = i
            pm.progressWindow(
                edit=True,
                progress=self.progress,
                status='Rigging Roll Bone {}/{}... ({})'.format(
                    self.progress, len(self.roll_jnts), roll_jnt))
            LOGGER.debug('{}- {}'.format(SPACE, roll_jnt))
            # roll_parent = mc.listRelatives(roll_jnt, p=True)[0]
            roll_parent = roll_jnt.getParent()
            LOGGER.debug('{}roll_parent: {}'.format(SPACE * 2, roll_parent))

            # roll_drivers = mc.listRelatives(roll_parent, c=True)
            roll_drivers = roll_parent.getChildren()
            for exception in self.roll_exceptions:
                if exception in roll_drivers:
                    roll_drivers.remove(exception)

            roll_drivers.remove(roll_jnt)
            if len(roll_drivers) > 1:
                raise RuntimeError(
                    "Too much roll_driver candidates for {}".format(roll_jnt))

            roll_driver = roll_drivers[0]
            LOGGER.debug('{}roll_driver: {}'.format(SPACE * 2, roll_driver))

            driver_attr = '{}.rx'.format(roll_driver)
            if self.foot in roll_driver:
                pma = pm.createNode(
                    'plusMinusAverage', n='{}_pma'.format(roll_jnt))
                # mc.setAttr("{}.operation".format(pma), 3)
                pma.operation.set(3)
                for i, axis in enumerate('xy'):
                    pm.connectAttr(
                        '{}.r{}'.format(roll_driver.name(), axis),
                        '{}.input1D[{}]'.format(pma.name(), (i + 1)))
                    driver_attr = '{}.output1D'.format(pma)

            mult = pm.createNode(
                'multDoubleLinear', n='{}_roll_mult'.format(roll_jnt))
            pm.connectAttr(driver_attr, mult.input1)
            mult.input2.set(0.5)
            pm.connectAttr(mult.output, roll_jnt.rx)

    def _rig_fk(self, jnt_dict):
        for jnt, children_dict in jnt_dict.items():
            jnt = pm.PyNode(jnt)
            if jnt in self.roll_jnts:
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
            scale_factor = get_scale_factor(jnt)

            # Create new items for each joint in the hierarchy
            input_jnt = create_joint(get_input_name(jnt))
            anim_input_null = create_joint(get_anim_input_null_name(jnt))
            anim_null = create_joint(get_anim_null_name(jnt))
            anim_output = create_joint(get_anim_output_name(jnt))

            ik_jnt = None
            ik_fingers_jnt = None
            LOGGER.debug('{}Looking if {} is one of the ik_jnts...'.format(
                SPACE * 2, jnt))
            if jnt in self.base_jnts_with_ik:
                LOGGER.debug(
                    '{}{} is one of the ik_jnts. Creating ik_jnt...'.format(
                        SPACE * 3, jnt))
                ik_jnt = create_joint(get_ik_name(jnt))
                if jnt.endswith(self.hand):
                    ik_fingers_jnt = create_joint(
                            get_ik_name(jnt.replace(self.hand, 'Fingers')))
                    LOGGER.debug(
                        '{}ik_fingers_jnt: {}'.format(
                            SPACE * 4, ik_fingers_jnt))
                LOGGER.debug('{}ik_jnt: {}'.format(SPACE * 4, ik_jnt))

            # anim = create_controller(
            #     'Circle', name=jnt, suffix='anim', direction=self.primary_axis,
            #     scale=(scale_factor,) * 3)
            anim = create_controller(core_name=jnt,
                                     shape_preset=ShapePreset.CIRCLE,
                                     shape_direction=self.primary_axis,
                                     scale=Vector3(scale_factor,
                                                   scale_factor,
                                                   scale_factor))

            # anim = mc.parent(anim, anim_null)[0]
            pm.parent(anim, anim_null)
            # anim_null = mc.parent(anim_null, anim_input_null)[0]
            pm.parent(anim_null, anim_input_null)
            LOGGER.debug('{}input_jnt: {}'.format(SPACE * 2, input_jnt))
            LOGGER.debug('{}anim_input_null: {}'.format(
                SPACE * 2, anim_input_null))
            LOGGER.debug('{}anim_null: {}'.format(SPACE * 2, anim_null))
            LOGGER.debug('{}anim: {}'.format(SPACE * 2, anim))
            LOGGER.debug('{}anim_output: {}'.format(SPACE * 2, anim_output))
            LOGGER.debug('{}ik_jnt: {}'.format(SPACE * 2, ik_jnt))

            if jnt != self.root:
                # parent input_jnt like jnt
                input_jnt = parent_like_jnt(input_jnt, jnt, get_input_name)
                anim_input_null = parent_like_jnt(anim_input_null, jnt,
                                                  get_anim_name)
                anim_output = parent_like_jnt(anim_output, jnt,
                                              get_anim_output_name)
                if ik_jnt:
                    ik_jnt = parent_like_jnt(ik_jnt, jnt, get_ik_name,
                                             alt_callback=get_anim_output_name)

            # place input_jnt like jnt
            for item in (input_jnt, anim_input_null, anim_output):
                place_like_jnt(item, jnt)
            if ik_jnt:
                place_like_jnt(ik_jnt, jnt)
                mimic_radius(ik_jnt, jnt)
                if ik_fingers_jnt:
                    place_like_jnt(ik_fingers_jnt, jnt)
                    anim_grp = get_system_grp(f'{jnt}_anim_grp')
                    self.anim_grps[jnt] = anim_grp
                    # ik_fingers_jnt = mc.parent(ik_fingers_jnt, anim_grp)[0]
                    pm.parent(ik_fingers_jnt, anim_grp)

            # connect attributes
            pm.parentConstraint(anim, anim_output)
            pm.scaleConstraint(anim, anim_output)
            connect_items(input_jnt, anim_input_null, anim_output, jnt)
            if ik_jnt:
                LOGGER.debug('{}Rigging ik_fk_blend...'.format(SPACE * 2))
                self.ik_switch_attrs[jnt.name()] = ik_fk_blend(
                    ik_jnt, anim_output, jnt)

            # Add orient and scale Constraint Switch for FK Controllers
            LOGGER.debug(
                'Looking if jnt {} is in self.orient_switch_items {}...'
                .format(jnt, self.orient_switch_items))
            if jnt in self.orient_switch_items:
                LOGGER.debug('{}Adding orient switch...'.format(SPACE * 2))
                base_ancestors = get_all_ancestors(jnt)
                LOGGER.debug('base_ancestors: {}'.format(base_ancestors))
                leader_items = []
                LOGGER.debug('Looking for leader_items...')
                LOGGER.debug('{}base_ancestors:'.format(SPACE))
                for ancestor in base_ancestors:
                    LOGGER.debug('{}- {}'.format(SPACE * 2, ancestor))

                    LOGGER.debug('{}ancestor.name() {}'.format(
                        SPACE * 3, ancestor.name()))
                    # pprint.pprint(self.anims)
                    leader_item = self.anims.get(ancestor.name(), 'World')
                    LOGGER.debug('{}leader_item: {}'.format(
                        SPACE * 3, leader_item))
                    if leader_item is not 'World':
                        leader_item = pm.PyNode(leader_item)
                    leader_items.append(leader_item)
                if base_ancestors:
                    # leader_items = [
                    #     pm.PyNode(self.anims.get(_.name(), 'World'))
                    #     for _ in base_ancestors]
                    LOGGER.debug('{}leader_items:'.format(SPACE * 2))
                    for item in leader_items:
                        LOGGER.debug('{}- {} ({})'.format(
                            SPACE * 3, item, type(item)))
                    add_constraint_switch(constraint_types=['orient', 'scale'],
                                          leader_items=leader_items,
                                          constrained_items=[anim_null, ],
                                          control_object=anim,
                                          default_leader_index=0,
                                          maintain_offset=True)
                    if not pm.objExists('world_parent_grp'):
                        raise RuntimeError('world_parent_grp does not exist.')

            self.inputs[str(jnt)] = str(input_jnt)
            self.anim_input_nulls[str(jnt)] = str(anim_input_null)
            self.anim_nulls[str(jnt)] = str(anim_null)
            self.anims[str(jnt)] = str(anim)
            self.anim_outputs[str(jnt)] = str(anim_output)
            if ik_jnt:
                self.ik_jnts[str(jnt)] = str(ik_jnt)
                if ik_fingers_jnt:
                    self.ik_fingers_jnts[str(jnt)] = str(ik_fingers_jnt)

            if children_dict:
                self._rig_fk(children_dict)

    def _patch_pelvis(self):
        hips_anim = self.anims.get(self.hips)
        LOGGER.debug('{}hips_anim: {}'.format(SPACE, hips_anim))
        if not hips_anim:
            LOGGER.debug(
                'No hips_anim nammed {} could be found. Skipping '
                '_patch_pelvis().'.format(hips_anim))
            return

        # Get Hips informations
        # hips_anim_parent = mc.listRelatives(hips_anim, p=True)[0]
        hips_anim_parent = hips_anim.getParent()
        # hips_radius = mc.getAttr('{}.radius'.format(self.hips))
        hips_radius = self.hips.radius.get()

        # Rename Hips_anim in Pelvis_anim
        pelvis_anim = pm.rename(hips_anim, '{}Pelvis_anim'.format(
            self.namespace))
        self.anims['Pelvis'] = pelvis_anim

        # Create new Hips_anim
        hips_anim = create_preset_curve(shape_preset='Square',
                                        shape_direction=self.primary_axis,
                                        scale=[hips_radius, ] * 3,
                                        name=hips_anim)
        self.anims['Hips'] = hips_anim
        # hips_anim = mc.parent(hips_anim, pelvis_anim, r=True)[0]
        pm.parent(hips_anim, pelvis_anim, r=True)
        # hips_anim = mc.parent(hips_anim, hips_anim_parent)[0]
        pm.parent(hips_anim, hips_anim_parent)

        # Parent Pelvis_anim to Hips_anim
        # pelvis_anim = mc.parent(pelvis_anim, hips_anim)[0]
        pm.parent(pelvis_anim, hips_anim)

        # Re Assign Hips children
        # pelvis_children = mc.listRelatives(pelvis_anim, type='transform')
        pelvis_children = pelvis_anim.getChildren(type='transform')
        legs_jnt_nulls = [
            _ for _ in pelvis_children
            if self.leg in _ and _ in list(self.anim_input_nulls.values())]
        hips_children = [_ for _ in pelvis_children if _ not in legs_jnt_nulls]
        LOGGER.debug('self.anim_input_nulls:')
        for item in list(self.anim_input_nulls.values()):
            LOGGER.debug('{}{}'.format(SPACE, item))
        for limb in ('Hips', 'Pelvis'):
            LOGGER.debug(
                "{}self.anims['{}']: {}".format(
                    SPACE * 2, limb, self.anims[limb]))
        pm.parent(hips_children, hips_anim)

        # Add Square shape to Reference_anim
        reference_anim = self.anims.get(self.root)
        ref_shape_item = create_preset_curve(shape_preset='Square',
                                             shape_direction=self.world_up,
                                             scale=[hips_radius, ] * 3,
                                             name='new_preset_curve#')
        add_nurbs_shape_to_item(reference_anim, ref_shape_item,
                                replace_shape=True, scale=(1, ) * 3,
                                smart_resize=False)
        pm.select(clear=True)
        pm.delete(ref_shape_item)

    def _set_display(self):
        for anims in (
                list(self.anims.values()), self.ik_anims, list(self.ik_pvs.values())):
            LOGGER.debug('{}anims: {}'.format(SPACE, anims))
            if not anims:
                continue
            for anim in anims:
                anim = pm.PyNode(anim)
                LOGGER.debug('{}anim: {}'.format(SPACE * 2, anim))
                set_auto_color([anim])

        rig_layer = add_to_display_layer([self.anim_grp], 'Rig', 17)
        mocap_layer = add_to_display_layer(list(self.inputs.values()), 'Mocap',
                                           13)
        # mc.setAttr('{}.displayType'.format('Geo'), 2)
        geo_layer = pm.PyNode('Geo')
        geo_layer.displayType.set(2)

        for layer, v in (
                [rig_layer, True], ['Skin', False], [mocap_layer, False]):
            # mc.setAttr('{}.v'.format(layer), v)
            layer = pm.PyNode(layer)
            layer.v.set(v)

    def _clean_outliner(self):
        for grp, items in self.items_to_clean.items():
            LOGGER.debug('grp: {}'.format(grp))
            LOGGER.debug('items: {}'.format(items))
            grp = pm.PyNode(grp)
            if type(items) in (tuple, list):
                items = [pm.PyNode(item) for item in items]
            self.progress += 1
            pm.progressWindow(
                edit=True,
                progress=self.progress,
                status='Parenting item {}/{}'.format(
                    self.progress, len(self.items_to_clean)))

            pm.parent(items, get_system_grp(grp))

        # Lock items
        items_to_lock = get_suffix_items(['skin', 'grp', 'null', 'ik_handle'])
        hide_items_local_axes(items_to_lock)
        lock_items(items_to_lock)

        # Set Joint Draw Style to None
        set_draw_style(
            list(self.anim_input_nulls.values()) + list(self.anim_nulls.values()),
            JointDisplayModes.NONE)
        pm.select(clear=True)

    def _override_arms_axes(self):
        for side in self.sides:
            sided_limb = pm.PyNode('{}{}'.format(side, self.arm))

            anim_null = pm.PyNode(self.anim_nulls.get(str(sided_limb)))
            LOGGER.debug('{}anim_null: {}'.format(SPACE, anim_null))

            anim = pm.PyNode(self.anims.get(str(sided_limb)))
            LOGGER.debug('{}anim: {}'.format(SPACE, anim))

            # item_children = mc.listRelatives(sided_limb, c=True)
            item_children = sided_limb.getChildren()
            item_child = item_children[0]

            distance = get_distance_between_items(sided_limb, item_child)
            world_aim_axis = self.primary_axis
            world_up_axis = self.secondary_axis

            # get primary axis
            aim_axis_vec = get_closest_axis(sided_limb, ignore_axis=(0, 0, 0),
                                            target_world_axis=world_aim_axis)
            LOGGER.debug('aim_axis_vec: {}'.format(aim_axis_vec))

            # get secondary axis
            up_axis_vec = get_closest_axis(sided_limb,
                                           ignore_axis=aim_axis_vec,
                                           target_world_axis=world_up_axis)
            LOGGER.debug('up_axis_vec: {}'.format(up_axis_vec))

            item_pos = pm.xform(sided_limb, q=True, ws=True, t=True)
            targets = []
            for name, axis in (['aim', world_aim_axis], ['up', world_up_axis]):
                LOGGER.debug('{}- {}'.format(SPACE, name))

                target = create_joint('tmp_{}'.format(name))
                LOGGER.debug('{}target: {}'.format(SPACE * 2, target))
                LOGGER.debug('{}target: {}, axis: {}'.format(
                    SPACE * 2, target, axis))
                pos = [p + (a * distance) for a, p in zip(axis, item_pos)]
                LOGGER.debug('{}pos: {}'.format(SPACE * 2, pos))
                pm.xform(target, ws=True, t=pos)
                targets.append(target)
            aim, up = targets

            # Apply aim constraint
            # anim_null_children = mc.listRelatives(anim_null, c=True)
            anim_null_children = anim_null.getChildren()
            # anim_null_children = mc.parent(anim_null_children, w=True)
            pm.parent(anim_null_children, w=True)
            LOGGER.debug('{}anim_null_children: {}'.format(
                SPACE, anim_null_children))

            orient_null = pm.createNode(
                'transform', n='{}_orient_null'.format(anim))
            # orient_null = mc.parent(orient_null, anim_null, r=True)[0]
            pm.parent(orient_null, anim_null, r=True)
            aim_constraint = pm.aimConstraint(
                aim, orient_null,
                o=(0, 0, 0), w=1,
                aimVector=aim_axis_vec,
                upVector=up_axis_vec,
                worldUpType='object',
                worldUpObject=up)
            pm.select(clear=True)
            pm.delete(aim_constraint)
            pm.delete(targets)
            pm.parent(anim_null_children, orient_null)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    @undoable_break
    def run(self):
        self.progress = self._init_progress()
        try:

            # Break Previous Connections
            self.progress = self._start_step(
                self._break_connections, len(self.items))
            self._break_connections(self.children)

            # Rig Roll Bones
            if self.roll_jnts:
                self.progress = self._start_step(
                    self._rig_roll, len(self.roll_jnts))
                self._rig_roll()

            # FK
            self.progress = self._start_step(self._rig_fk, len(self.items))
            self._rig_fk(self.children)

            # IK
            self.progress = self._start_step(self._rig_ik, len(self.sides) * 2)
            self._rig_ik()

            # Patch Pelvis
            self.progress = self._start_step(self._patch_pelvis, 2)
            self._patch_pelvis()

            # Patch Fingers
            self.progress = self._start_step(self._patch_fingers, 2)
            self._patch_fingers()

            # Display Settings
            self.progress = self._start_step(
                self._set_display, len(self.sides) * 2)
            self._set_display()

            # Clean Outliner
            self.progress = self._start_step(
                self._clean_outliner, len(self.items_to_clean) * 2)
            self._clean_outliner()

            self.progress = self._start_step(
                self._override_arms_axes, len(self.sides))
            self._override_arms_axes()

            self.progress = self._start_step(self._store_version, 1)
            self._store_version()

            self.progress = self._start_step(self._store_asset_name, 1)
            self._store_asset_name()

            LOGGER.info('AutoRig performed successfully.')
        except Exception:
            self._end_progress()
            raise
        self._end_progress()
