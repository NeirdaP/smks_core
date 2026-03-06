from maya import cmds
from pymel import core as pm

from pymonk.src.maya.asset_utils import reset_all_assets_controllers_cmds
from smks_core.src.smks_utils.logging.utils import get_
from smks_core.src.smks_utils.logging import print_list
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.maya.core.nodes.attributes.enum_utils import (
    reorder_enum_attr)
from smks_core.src.maya.core.nodes.constraints.enums import ConstraintType
from smks_core.src.maya.core.nodes.constraints.get.cmds import (
    get_constraint_leaders)

from smks_core.src.maya.core.nodes.constraints.get.pymel import (
    get_incoming_constraint)
from smks_core.src.maya.core.nodes.dg.deformers.skin_clusters.get.cmds import (
    get_skin_clusters_from_selection)
from smks_core.src.maya.core.nodes.dg.deformers.skin_clusters.set.cmds import (
    reset_skin_cluster)

from smks_core.src.maya.core.nodes.dag.constants import MAYA_IDENTITY
from smks_core.src.projects.JOBS.patches.abstract_patcher import (
    AbstractPatcher)
from smks_core.src.projects.JOBS.patches.config import (COG_NULL,
                                                        HUMAN_RIG_COMPOUND_GRP,
                                                        SIDES, ADULT_TEETH,
                                                        ADULT_SIZE,
                                                        DEFAULT_SIZE,
                                                        COG_HEELS_POS)
from smks_core.src.pymel.core.nodes.attributes.utils import set_enum_dv
from smks_core.src.smks_utils.python.decorators import try_report


class HumanPatcher(AbstractPatcher):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self._cog_null = pm.PyNode(COG_NULL)

        self._eyelashes_attr = self.maya_attr('lod_anim.eyelashes')
        self._woman_lips_attr = self.maya_attr('lod_anim.woman_lips')
        # self._woman_lips_attr = self.maya_attr('gender_ctrl.female')
        # self._female_attr = self.maya_attr('gender_anim.female')

        self.log.info(f'self.eyelashes_attr: {self.eyelashes_attr}')
        self.log.info(f'self.lineup_attr: {self.lineup_attr}')
        self.log.info(f'self.woman_lips_attr: {self.woman_lips_attr}')

        self._is_adult = self.kitsu.is_adult(self.asset_name)
        self._is_woman = self.kitsu.is_woman(self.asset_name)
        self._has_eyelashes = self.kitsu.has_eyelashes(self.asset_name)
        self._has_heels = self.kitsu.needs_heels_patch(self.asset_name)

        self._has_gloves = self.kitsu.wears_gloves(self.asset_name)

        self.log.info(f'self.is_adult: {self.is_adult}')
        self.log.info(f'self.is_woman: {self.is_woman}')
        self.log.info(f'self.has_heels: {self.has_heels}')
        self.log.info(f'self.has_eyelashes: {self.has_eyelashes}')

        print_list(self.casting, 'casting')

    @property
    def rig_compound_grp(self):
        return HUMAN_RIG_COMPOUND_GRP

    @property
    def general_settings(self):
        return [('c_jaw_anim.shirt_auto_follow', 0),
                ('c_shirt_shoulder_front_auto_follow_10_mdl.input2', 0.3),
                ('l_eye_center_anim.auto_squash', 1),
                ('r_eye_center_anim.auto_squash', 1), ]

    @property
    def is_adult(self) -> bool:
        """True if character is adult, according to Kitsu, False otherwise."""
        return self._is_adult

    @property
    def is_woman(self) -> bool:
        """
        True if character is a woman, according to Kitsu, False otherwise.
        """
        return self._is_woman

    @property
    def has_heels(self) -> bool:
        """
        True if character has a high heel shoe shopping prop cast,
        False otherwise.
        """
        return self._has_heels

    @property
    def has_gloves(self) -> bool:
        return self._has_gloves

    @property
    def has_eyelashes(self) -> bool:
        """
        True if character is a woman, according to Kitsu, False otherwise.
        """
        return self._has_eyelashes

    @property
    def cog_null(self):
        return self._cog_null

    @property
    def female_attr(self) -> pm.Attribute:
        return self._female_attr

    @property
    def eyelashes_attr(self) -> pm.Attribute:
        return self._eyelashes_attr

    @property
    def woman_lips_attr(self) -> pm.Attribute:
        return self._woman_lips_attr

    @staticmethod
    def reset_and_lock_xform(name):
        transform_node = pm.PyNode(name)
        pm.xform(transform_node, ws=True, matrix=MAYA_IDENTITY)
        transform_node.t.set(lock=True)
        transform_node.r.set(lock=True)
        transform_node.s.set(lock=True)

    @try_report
    def set_eyes(self):
        for side in SIDES:
            self._store_and_set_attr(attr=f'{side}_eye_center_anim.kid',
                                     value=1 - self.is_adult)
            self.reset_and_lock_xform(f'{side}_eye_anim_grp')

    def _get_teeth_enum_search(self):
        if self.is_adult:
            self.log.info(f'Asset {self.asset_name} is adult.')
            search = ADULT_TEETH
        else:
            self.log.info(f'Asset {self.asset_name} is a child.')
            # search = None
            # for teeth_name, asset_names_list in ASSET_NAME_TO_TEETH.items():
            #     if self.asset_name in asset_names_list:
            #         search = teeth_name
            if self.asset_name.startswith('bernard'):
                search = 'bernard'
            else:
                search = 'mono_discarded'

        self.log.info(f'{get_(1)}Returning teeth: {search}')
        return search

    @try_report
    def set_teeth(self):
        value = None
        self.log.info(f'Setting teeth to {value}.')

        search = self._get_teeth_enum_search()

        for prefix in ('low', 'upp'):
            full_attr = f'{prefix}erteeth_1_anim.geometry_visibility_switch'
            set_enum_dv(full_attr, search)

    def fix_teeth_order(self):
        # Usage Example
        reorder_enum_attr("pSphere1", "myEnumAttr",
                          ["OptionA", "OptionC", "OptionB"])

    def _get_size_value(self):
        if self.is_adult:
            self.log.info(f'Current asset is tagged as an adult and will be '
                          f'upscale to: {ADULT_SIZE}.)')
            return ADULT_SIZE
        else:
            return DEFAULT_SIZE

    @try_report
    def woman_lips_patch(self):
        """Apply roll offset to the foot ik nulls in order to lift the heels at
            a proper height for high heels shoes."""
        self.log.info('Applying woman_lips_patch...')
        # value = self.is_woman
        # self.log.info(f'Setting female_attr: {self.female_attr} to value: '
        #               f'{value}')
        # self.female_attr.set(value)

        attr = self.woman_lips_attr
        value = 10 if self.is_woman else 0
        pm.addAttr(attr, e=True, dv=value)
        attr.set(value)

    def connect_female_attr(self):
        pm.connectAttr(self.female_attr,
                       f'{self.namespace}ctrl_anim.Woman')
        self.female_attr.set(0)
        pm.parentConstraint('position_anim', 'gender_anim_null', mo=True)

    def _patch_space_switch_parents(self):
        suffix = '_parent'
        self.log.info('Patching space switch parents...')
        for side in 'lr':
            self.log.info(f'{get_(1)}side: {side}')
            for limb, ref_limb in (('hand', 'chest'), ('foot', 'world')):
                self.log.info(f'{get_(2)}limb: {limb}')
                self.log.info(f'{get_(2)}ref_limb: {ref_limb}')
                base_name = f'{side}_{limb}_ik'
                parents = pm.ls(f'{base_name}*{suffix}')

                ref_parent = None
                for i, parent in enumerate(parents):
                    if ref_limb in parent.shortName():
                        ref_parent = parents.pop(i)
                self.log.info(f'{get_(3)}ref_parent: {ref_parent}')

                ref_matrix = pm.xform(ref_parent, q=True, ws=True, matrix=True)
                self.log.info(f'{get_(4)}ref_matrix: {ref_matrix}')
                for parent in parents:
                    self.log.info(f'{get_(3)}parent: {parent}')

                    pre_matrix = pm.xform(parent, q=True, ws=True,
                                          matrix=True)
                    self.log.info(f'{get_(4)}pre_matrix: {pre_matrix}')

                    pm.xform(parent, ws=True, matrix=ref_matrix)
                    post_matrix = pm.xform(parent, q=True, ws=True,
                                           matrix=True)
                    self.log.info(f'{get_(4)}post_matrix: {post_matrix}')
                    parent_constraint = get_incoming_constraint(
                            parent, ConstraintType.PARENT)
                    leaders = get_constraint_leaders(parent_constraint)
                    pm.parentConstraint(leaders[0],
                                        parent_constraint,
                                        e=True, maintainOffset=True)

                    final_matrix = pm.xform(parent, q=True, ws=True,
                                            matrix=True)
                    self.log.info(f'{get_(4)}final_matrix: {final_matrix}')

    def _patch_cog_null(self):
        """
        Set cog_null's position higher to keep legs tensed when heels offset
        is applied.
        """
        self.log.info('Patching cog_null...')
        self.log.info('Unlocking cog_null translations...')
        self.cog_null.t.set(lock=False)
        self.log.info(f'Setting cog_null translations to: {COG_HEELS_POS}')
        pm.xform(self.cog_null, ws=True, t=COG_HEELS_POS)
        self.log.info(f'ReLocking cog_null translations')
        self.cog_null.t.set(lock=True)

        self._patch_space_switch_parents()

    @try_report
    def _patch_heels_settings(self):
        loc_settings = (
            ('r', 'heel', [0.0, 0.0, 1.732]),
            ('l', 'heel', [0.0, 0.0, 1.732]),
            ('l', 'out', [-0.8427558155153605, 0.0, 0.0]),
            ('l', 'in', [0.111761546723951, 0.0, 0.0]),
            ('r', 'out', [0.8427558155153605, 0.0, 0.0]),
            ('r', 'in', [-0.111761546723951, 0.0, 0.0])
        )
        for side, part, value in loc_settings:
            loc = f'{side}_sole_{part}_pos_offset_loc'
            self.log.info(f'Setting loc: {loc} to value: {value}')
            cmds.xform(loc, ws=False, r=True, t=value)

    @try_report
    def set_heels_patch(self, core_name=f'foot_ik_null',
                        attr_name='roll_offset', offset=20,
                        prop_name='shoes002'):
        """
        Apply roll offset to the foot ik nulls in order to lift the heels at a
        proper height for high heels shoes.
        """
        if self.has_heels:
            self.log.info('Applying Heels patch...')
            for side in SIDES:
                self.log.info(f'{SPACE}- side: {side}')
                attribute = pm.PyNode(f'{self.namespace}{side}_{core_name}'
                                      f'.{attr_name}')
                self.log.info(f'{SPACE * 2}attribute: {attribute}')
                self.log.info(f'{SPACE * 2}Setting attribute\'s value to '
                              f'offset: {offset}')
                attribute.set(offset)

                expected_namespace = f'{prop_name}_id?'
                geometries = cmds.ls(f'pr_{prop_name}_{side}_msh',
                                     recursive=True)
                assert len(geometries) == 1, (f'Expected exactly 1 geometry, '
                                              f'got: {geometries}')
                skin_clusters = get_skin_clusters_from_selection(geometries)
                reset_skin_cluster(skin_clusters)
            self._patch_cog_null()
            self._patch_heels_settings()

    @try_report
    def nails_fix(self):
        if self.has_gloves:
            self.log.info('Applying nails fix...')
            for side in ('left', 'right'):
                cmds.setAttr(f'{side}_nails_fix_grp.Weight', 1)

    @try_report
    def set_eyelashes(self):
        value = self.is_woman
        if 'paola' in self.asset_name:
            value = True
        attr = self.eyelashes_attr

        self.log.info(f'Setting eyelashes to: {value}')
        self.log.info(f'attr: {attr}')
        self.log.info(f'attr2: {attr}')
        pm.addAttr(attr, e=True, dv=value)
        new_dv = pm.addAttr(attr, q=True, dv=value)
        self.log.info(f'new_dv: {new_dv}')
        attr.set(value)

    @try_report
    def set_woman_lips(self):
        self.woman_lips_patch()
        # self.connect_female_attr()

    def run(self):

        self.log.info(f'Patching character: {self.asset_name}...')
        if self.asset_name == 'generic02':
            self.log.warning('generic02 should not be patched and will be '
                             'skipped.')
            return
        elif self.asset_name.startswith('dog'):
            self.log.error(f'{self.asset_name} is detected as a dog '
                          f'character which should not be patched with the '
                          f'HumanPatcher. Please Refer to DogPatcher instead.')
            return

        self.set_eyes()  # Technical Settings
        self.set_teeth()  # Technical Settings

        self.set_eyelashes()  # Technical Settings
        self.set_woman_lips()
        self.set_heels_patch()  # Technical Settings

        self.nails_fix() # Technical Settings

        self.remove_unnecessary_limbs()  # Optim

        actually_cast = self.patch_visibility()
        self.check_casting(actually_cast)  # Quality Check

        self.hide_and_show_rig_grps()  # Animation Settings
        self.set_general_settings()  # Animation Settings

        self.delete_guides_grp()  # Optim
        self.remove_skin_proxies()  # Optim

        self.set_lineup_size()  # Technical Settings

        self.set_casting_conditional_settings()  # Technical Settings

        self.set_asset_specific_settings()  # Technical Settings

        reset_all_assets_controllers_cmds()  # Animation Settings

        self.check_bake_output()

        super().run()
