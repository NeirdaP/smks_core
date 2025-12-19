# Maya
from maya import cmds

# Pymel
import pymel.core as pm

# Core
from smks_core.src.smks_utils.logging.utils import get_
from smks_core.src.smks_utils.logging.constants import SPACE

# Core - Maya
from smks_core.src.maya.core.constants import DEFAULT_SIZE
from smks_core.src.maya.core.nodes.constraints.enums import ConstraintType
from smks_core.src.maya.core.nodes.constraints.get.cmds import (
    get_constraint_leaders)

from smks_core.src.maya.core.nodes.constraints.get.pymel import (
    get_incoming_constraint)
from smks_core.src.maya.core.nodes.dg.deformers.skin_clusters.get.cmds import (
    get_skin_clusters_from_selection)
from smks_core.src.maya.core.nodes.dg.deformers.skin_clusters.set.cmds import (
    reset_skin_cluster)
from smks_core.src.projects.JOBS.patches.abstract_patcher import (
    AbstractPatcher)
from smks_core.src.projects.JOBS.patches.config import ADULT_SIZE
from smks_core.src.projects.METI.kitsu_controller.meti_kitsu_controller import(
    MetiKitsuController)
from smks_core.src.projects.METI.patches.config import (NAMESPACE, COG_NULL,
                                                        COG_HEELS_POS, SIDES,
                                                        ADULT_TEETH,
                                                        ASSET_NAME_TO_TEETH)
from smks_core.src.smks_utils.python.decorators import try_report
from smks_core.src.pymel.core.nodes.attributes.utils import set_enum_dv

from smks_core.src.maya.core.nodes.dag.constants import MAYA_IDENTITY

# Pymonk
from pymonk.src.maya.asset_utils import reset_all_assets_controllers_cmds


class CharacterPatcher(AbstractPatcher):

    def __init__(self, asset_name: str, logger):
        super().__init__(asset_name, tags=None, logger=logger)

        self.kitsu = MetiKitsuController()

        self.namespace = NAMESPACE
        self._cog_null = self.maya_node(COG_NULL)

        self._lineup_attr = self.maya_attr(f'position_anim.lineupSize')
        self._eyelashes_attr = self.maya_attr(f'lod_anim.eyelashes')
        self._woman_lips_attr = self.maya_attr(f'lod_anim.woman_lips')

        self._is_adult = self.kitsu.is_adult(self.asset_name)
        self._is_woman = self.kitsu.is_woman(self.asset_name)
        self._has_eyelashes = self.kitsu.has_eyelashes(self.asset_name)

        self.log.info(f'self.is_adult: {self.is_adult}')
        self.log.info(f'self.is_woman: {self.is_woman}')
        self.log.info(f'self.has_heels: {self.has_heels}')
        self.log.info(f'self.has_eyelashes: {self.has_eyelashes}')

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
    def woman_lips_attr(self) -> pm.Attribute:
        return self._woman_lips_attr

    @property
    def eyelashes_attr(self) -> pm.Attribute:
        return self._eyelashes_attr

    @property
    def has_heels(self) -> bool:
        """
        True if character has a high heel shoe shopping prop cast,
        False otherwise.
        """
        mesh_name = 'pr_shoes002_grp'
        self.log.info(f'Looking for heels mesh: {mesh_name}')
        if pm.ls(mesh_name):
            self.log.info('Found it!')
            return True
        else:
            self.log.info('Could not find it.')
            return False

    @property
    def has_eyelashes(self) -> bool:
        """
        True if character is a woman, according to Kitsu, False otherwise.
        """
        return self._has_eyelashes

    @property
    def lineup_attr(self) -> pm.Attribute:
        return self._lineup_attr

    @property
    def cog_null(self):
        return self._cog_null

    def maya_attr(self, node_attr) -> pm.Attribute:
        assert '.' in node_attr, 'Expected attr name including .'
        return pm.PyNode(f'{self.namespace}{node_attr}')

    def maya_node(self, node_name: str) -> pm.Attribute:
        return pm.PyNode(f'{self.namespace}{node_name}')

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
    def woman_lips_patch(self):
        """Apply men/child or woman lips if needed."""
        self.log.info('Applying woman_lips_patch...')
        # value = self.is_woman
        # self.log.info(f'Setting female_attr: {self.female_attr} to value: '
        #               f'{value}')
        # self.female_attr.set(value)

        attr = self.woman_lips_attr
        value = 10 if self.is_woman else 0
        pm.addAttr(attr, e=True, dv=value)
        attr.set(value)

    @try_report
    def set_woman_lips(self):
        self.woman_lips_patch()

    def _patch_space_switch_parents(self):
        """
        Adjusts space switch parent matrices for IK controls on specified limbs.
        Iterates over left and right sides to align parent matrices for `hand` and `foot` IK controls with a reference parent. Ensures consistent transformations by updating parent constraints.
        """

        suffix = '_parent'
        self.log.info('Patching space switch parents...')
        for side in 'lr':
            self.log.info(f'{get_(1)}side: {side}')
            for limb, ref_limb in (('hand', 'chest'), ('foot', 'world')):
                self.log.info(f'{get_(2)}limb: {limb}')
                self.log.info(f'{get_(2)}ref_limb: {ref_limb}')
                base_name = f'{side}_{limb}_ik'
                parents = pm.ls(f'{base_name}*{suffix}', recursive=True)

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
            ('r', 'heel', [0.0, 0.0, 1.732]), ('l', 'heel', [0.0, 0.0, 1.732]),
            ('l', 'out', [-0.8427558155153605, 0.0, 0.0]),
            ('l', 'in', [0.111761546723951, 0.0, 0.0]),
            ('r', 'out', [0.8427558155153605, 0.0, 0.0]),
            ('r', 'in', [-0.111761546723951, 0.0, 0.0]))
        for side, part, value in loc_settings:
            loc = f'{side}_sole_{part}_pos_offset_loc'
            self.log.info(f'Setting loc: {loc} to value: {value}')
            cmds.xform(f'{self.namespace}{loc}', ws=False, r=True, t=value)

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
                attribute = self.maya_attr(f'{side}_{core_name}.{attr_name}')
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

    def _get_teeth_enum_search(self):
        if self.is_adult:
            search = ADULT_TEETH
            self.log.info(f'Asset {self.asset_name} is adult.')
        else:
            search = None
            for teeth_name, asset_names_list in ASSET_NAME_TO_TEETH.items():
                if self.asset_name in asset_names_list:
                    search = teeth_name

            if not search:
                search = 'mono_discarded'
            self.log.info(f'Asset {self.asset_name} is a child.')
        self.log.info(f'{get_(1)}Returning teeth: {search}')
        return search

    @try_report
    def set_teeth(self):
        value = None
        self.log.info(f'Setting teeth to {value}.')

        search = self._get_teeth_enum_search()

        for prefix in ('low', 'upp'):
            full_attr = self.maya_attr(
                    f'{prefix}erteeth_1_anim.geometry_visibility_switch')
            set_enum_dv(str(full_attr), search)

    def _get_size_value(self):
        if self.is_adult:
            self.log.info(f'Current asset is tagged as an adult and will be '
                          f'upscale to: {ADULT_SIZE}.)')
            return ADULT_SIZE
        else:
            return DEFAULT_SIZE

    @try_report
    def set_lineup_size(self):
        size = self._get_size_value()
        self.log.info(f'Setting lineup size to: {size} and locking it...')
        self.log.info(f'{get_(1)}Setting {self.lineup_attr} to value: {size}.')
        self.lineup_attr.set(lock=False)
        self.lineup_attr.set(size, lock=True)

    @try_report
    def set_eyes(self):
        value = 1 - self.is_adult
        self.log.info(f'Setting eyes to {value}.')
        for side in SIDES:
            kid_attr = self.maya_attr(f'{side}_eye_center_anim.kid')
            self.log.info(f'{get_(1)}Setting {kid_attr} to value: {value}.')
            kid_attr.set(value)
            eye_anim_grp = self.maya_node(f'{side}_eye_anim_grp')
            pm.xform(eye_anim_grp, ws=True, matrix=MAYA_IDENTITY)
            eye_anim_grp.t.set(lock=True)
            eye_anim_grp.r.set(lock=True)
            eye_anim_grp.s.set(lock=True)

    # @try_report
    # def remove_unnecessary_limbs(self):
    #     self.log.info('Remove unnecessary limbs...')
    #     # removable_limbs = self._get_removable_limbs_set_from_asset_casting()
    #     print_list(removable_limbs, 'removable_limbs')
    #     self._delete_removable_limbs(removable_limbs)

    @try_report
    def patch_visibility(self):
        """
        Set visibility to True, for important parts of the rig, such as:
        - facial_anim_grp
        - rig_compound_grp_children
        Returns:

        """
        transforms_to_show = pm.ls('facial_anim_grp', recursive=True)
        for transform in transforms_to_show:
            transform.v.set(True)

    def hide_and_show_rig_grps(self):
        settings = {'system_grp': False,
                    'additional_rig_grp': False,
                    'anim_grp': True,
                    'additionnal_anim_grp': True,
        }
        for name, visibility_state in settings.items():
            grp = self.maya_node(name)
            grp.v.set(visibility_state)

    @try_report
    def remove_skin_proxies(self):
        self.log.info(f'Removing skin_proxies...')
        for item in cmds.ls('*skin_prox*', recursive=True):
            try:
                self.log.info(f'{get_(1)}Removing item: {item} ...')
                cmds.delete(item)
            except Exception as e:
                self.log.warning(str(e))

    @try_report
    def set_asset_specific_settings(self):
        """
        example = {
            'bernard003': [('haircut034_Bernard003_fix_grp.Weight', 1), ],
            'bernard009': [('haircut034_Bernard009_fix_grp.Weight', 1), ],
            'bernard010': [('haircut034_Bernard010_fix_grp.Weight', 1), ],
            'bernard014': [('top010_fix_grp.weight', 1),
                           ('hands_fix_grp.Weight', 1),
                           ('right_nails_msh.visibility', 0),
                           ('left_nails_msh.visibility', 0), ],
            'paola001': [('shoes003_fix_grp.Weight', 0), ],
            'paola002': [('shoes003_fix_grp.Weight', 0), ],
        }
        Returns:

        """
        character_settings = {}
        for attr, value in character_settings.get(self.asset_name, []):
            cmds.setAttr(attr, value)

    def _fix_body_msh_parent(self):
        """
        Check if body_msh is parented to msh_grp and parent it if not.
        Raises:
            RuntimeError: if parenting does not succeed.
        """
        body_msh = 'body_msh'
        msh_grp = 'msh_grp'
        parent = cmds.listRelatives(body_msh, parent=True)[0]
        if parent != msh_grp:
            self.log.warning(f'{body_msh} is not parented to {msh_grp} like '
                             f'it should. Parenting it...')
            cmds.parent(body_msh, msh_grp)

        # check parenting is right.
        parent = cmds.listRelatives(body_msh, parent=True)[0]
        if parent != msh_grp:
            raise RuntimeError(f'Unable to parent {body_msh} to {msh_grp}.')


    def run(self):

        self.log.info(f'Patching character: {self.asset_name}...')
        if self.asset_name == 'generic001':
            self.log.info('generic02 should not be patched and will be skipped.')
            return

        self.set_eyes()  # Technical Settings
        self.set_teeth()  # Technical Settings

        self.set_eyelashes()  # Technical Settings
        self.set_woman_lips()
        self.set_heels_patch()  # Technical Settings

        # self.remove_unnecessary_limbs()  # Optim

        self.patch_visibility()

        self.hide_and_show_rig_grps()  # Animation Settings

        self.delete_guides_grp()  # Optim
        self.remove_skin_proxies()  # Optim

        self.set_lineup_size()  # Technical Settings
        self.set_asset_specific_settings()
        reset_all_assets_controllers_cmds()

        self._fix_body_msh_parent()

        super().run()
