from pathlib import Path

import pymel.core as pm
from maya import cmds

from maya_tools.supa.lib.py_tools.hook_scripts.hook_rig_patcher import HookRigPatcher
from smks_core.src.file.tools import get_constant_from_file_ast
from smks_core.src.linguistics.english.tools import print_list
from smks_core.src.logging.utils import get_
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.rigging.reset_attributes import (get_reset_data_dict,
                                                         store_reset_data)
from smks_core.src.pipe.kabaret.burrow.exceptions import BakeOutputError
from smks_core.src.python.decorators import try_report
from smks_core.src.projects.JOBS.kitsu_controller.jobs_kitsu_controller import JobsKitsuController
from smks_core.src.projects.JOBS.patches.config import (NAMESPACE,
                                                        DEFAULT_SIZE)
from smks_core.src.projects.JOBS.patches.exceptions import (
    MissingPropsError, NoRigCompoundGrpChildrenError)


class AbstractPatcher(HookRigPatcher):
    def __init__(self, asset_name: str, tags: list=None, logger=LOGGER):
        super().__init__(project_name='JOBS',
                         namespace=NAMESPACE, logger=logger)
        self.asset_name = asset_name
        self.tags = tags

        self.kitsu = JobsKitsuController()
        self.casting = self.kitsu.get_asset_casting(self.asset_name)

        # private attributes (properties)
        self._lineup_attr = self.maya_attr('position_anim.lineupSize')

        print(f'Printing with logger: {self.logger}')
        self.logger.info(f'self.asset_name: {self.asset_name}')
        self.logger.info(f'self.tags: {self.tags}')
        self.logger.info(f'self.logger: {self.logger}')
        self.logger.info(f'self.namespace: {self.namespace}')
        self.logger.info(f'self.pymonk_facade: {self.pymonk_facade}')
        self.logger.info(f'self.pymonk_asset: {self.pymonk_asset}')
        self.logger.info(f'self.kitsu: {self.kitsu}')
        self.logger.info('-------------')

    # region Properties
    @property
    def rig_compound_grp(self) -> str:
        raise NotImplementedError('Please override to return the appropriate '
                                  'long name.')

    @property
    def rig_compound_grp_children(self) -> list:
        """
        Return all transform children of the rig_compound_grp.
        """
        groups = pm.ls(f'{self.rig_compound_grp}|*', type='transform')
        if not groups:
            raise NoRigCompoundGrpChildrenError('No rig_compound_grp child '
                                                'could be found.')
        return groups

    @property
    def general_settings(self):
        return [('l_eye_center_anim.auto_squash', 1),
                ('r_eye_center_anim.auto_squash', 1), ]
    # endregion

    # region Static Methods
    @staticmethod
    def hide_and_show_rig_grps():
        settings = {
            'system_grp'          : False,
            'additional_rig_grp': False,
            'additional_system_grp': False,
            'anim_grp'            : True,
            'additional_anim_grp': True,
        }
        for name, visibility_state in settings.items():
            for item in pm.ls(name):
                item.v.set(visibility_state)
    # endregion

    # region Public Methods
    @try_report
    def check_casting(self, actually_cast):
        missing_props = []
        for cast in self.casting:
            if cast not in actually_cast:
                missing_props.append(cast)

        superfluous_props = []
        for cast in actually_cast:
            if cast not in self.casting:
                superfluous_props.append(cast)

        if superfluous_props:
            amount = len(superfluous_props)
            plural = ' not declared in casting has'
            if amount > 1:
                plural = 's not declared in casting have'
            self.logger.warning(f'{len(superfluous_props)} prop{plural} been '
                             f'found: {superfluous_props}')

        if missing_props:
            amount = len(missing_props)
            plural = ' declared in casting is'
            if amount > 1:
                plural = 's declared in casting are'
            raise MissingPropsError(f'{len(missing_props)} prop{plural} '
                                    f'missing: {missing_props}')

    @try_report
    def set_general_settings(self):
        for attribute, value in self.general_settings:
            self._store_and_set_attr(attribute, value)

    @try_report
    def remove_unnecessary_limbs(self):
        self.logger.info('Remove unnecessary limbs...')
        removable_limbs = self._get_removable_limbs_set_from_asset_casting()
        print_list(removable_limbs, 'removable_limbs')
        self._delete_removable_limbs(removable_limbs)

    @try_report
    def patch_visibility(self):
        """
        Set visibility to True, for important parts of the rig, such as:
        - facial_anim_grp
        - rig_compound_grp_children
        Returns:

        """
        transforms_to_show = pm.ls('facial_anim_grp')
        for transform in transforms_to_show:
            transform.v.set(True)

        self.logger.info('rig_compound_grps:')
        actually_cast = []
        for grp in self.rig_compound_grp_children:
            self.logger.info(f'{get_(1)}- grp: {grp}')
            children = grp.listRelatives(ad=True, type='transform')
            # children = grp.getChildren()
            if children:
                actually_cast.append(grp.name())
                grp.v.set(True)
                self.logger.info(f'{get_(2)}Has {len(children)} children:')
                for child in children:
                    self.logger.info(f'{get_(3)}{child}')
                    try:
                        child.v.set(True)
                    except Exception as e:
                        self.logger.warning(str(e))
            else:
                self.logger.info(f'{get_(2)}Has no child')
                connections = pm.listConnections(grp)
                self.logger.info(f'connections: {connections}')
                if not connections:
                    pm.delete(grp)
        return actually_cast

    @try_report
    def set_casting_conditional_settings(self):
        """Activate fix based on casting props."""
        conditional_settings = self._get_hook_constant('conditional_settings')
        self.logger.info('Conditional settings')
        for props_shopping, settings_dict in conditional_settings:
            self.logger.info(f'props_shopping: {props_shopping}')
            if all([prop in self.casting for prop in props_shopping]):
                self.logger.info(f'Using settings_dict: {settings_dict}')
                for attr, value in settings_dict.items():
                    self.logger.info(f'Setting {attr} to {value}...')
                    self._store_and_set_attr(attr, value)

    @try_report
    def set_asset_specific_settings(self):
        character_settings = self._get_hook_constant('character_settings')
        for attr, value in character_settings.get(self.asset_name, []):
            self.logger.info(f'Setting {attr} to {value}...')
            self._store_and_set_attr(attr, value)

    @try_report
    def delete_removable_limb_type(self, limb_type: str):
        """
        Delete the PymelLimb to remove all guides and controllers from the
        scene.
        Args:
            limb_type:
        Returns:
        """
        self.logger.info(f'Deleting removable limb_type: {limb_type} ...')
        limbs = self.pymonk_asset.filter_limbs(limb_label=limb_type,
                                               build_type=limb_type, side=None,
                                               increment=None)
        self.logger.info(f'{get_(1)}limbs: {limbs}')
        self.pymonk_asset.delete_limbs(limbs)

    @try_report
    def check_bake_output(self):
        bake_output_name = f'{self.asset_name}_bake_output'
        members = cmds.sets(bake_output_name, q=True)
        self.logger.info(f'{bake_output_name} members:')
        for member in members:
            self.logger.info(member)
        namespace = ''
        expected_nodes = [self.msh_grp, self.rig_compound_grp]
        for node_name in expected_nodes:
            item = f'{namespace}{node_name}'
            if item not in members:
                raise BakeOutputError(f'Expected {item} to be a member of the '
                                      f'{bake_output_name} set.')

    def run(self):
        self.lock_lineup_size()

        self.lock_rig()

        self.report.print_final_report()

        self.apply_patch_stamp()
    # endregion

    # region Private Methods
    def _get_size_value(self):
        return DEFAULT_SIZE

    def _store_and_set_attr(self, attr: str, value):
        """
        TODO - Move to maya.attributes
        Args:
            attr:
            value:

        Returns:

        """
        node, attr_name = attr.split('.')
        reset_data = get_reset_data_dict(node)
        self.logger.info(f'reset_data: {reset_data}')
        reset_data[attr_name] = value
        self.logger.info(f'reset_data: {reset_data}')
        store_reset_data(f'{node}', reset_data)
        self.logger.info(f'Setting attr: {attr} to value: {value}.')
        cmds.setAttr(attr, value)

    @try_report
    def _delete_removable_limbs(self, limb_types: set):
        self.logger.info(f'Removing {len(limb_types)} limbs')
        limbs_set = set()
        for limb_type in limb_types:
            self.logger.info(f'limb_type: {limb_type}')
            if ' ' in limb_type:
                raise ValueError('limb_type cannot contain any white space.')
            result = self.pymonk_asset.filter_limbs(limb_label=limb_type,
                                                    build_type=limb_type,
                                                    side=None,
                                                    increment=None)
            self.logger.info(f'result: {result}')
            if result:
                limbs_set.update(set(result))
            # self.delete_removable_limb_type(limb_type)
        limbs = list(limbs_set)
        self.logger.info(f'{get_(1)}limbs: {limbs}')
        self.pymonk_asset.delete_limbs(limbs)

    def _get_hook_script(self, name: str):
        return Path(self.hook_scripts_path, f'{name}.VALID.py')

    def _get_hook_constant(self, name: str):
        hook_path = self._get_hook_script(name.lower())
        return get_constant_from_file_ast(hook_path, name.upper())

    def _has_a_prop_cast(self, props) -> bool:
        """
        Return a boolean state if character needs a mustache limb or not,
        based on its Kitsu casting and the mustache_props tuple.
        """
        print_list(self.casting, 'self.casting')
        for prop in props:
            self.logger.info(f'Checking if {prop} is in casting...')
            if prop in self.casting:
                self.logger.info(f'{get_(1)}{prop} is in {self.asset_name}\'s '
                              f'casting!')
                return True
            self.logger.info(f'{get_(1)}{prop} is not in {self.asset_name}\'s '
                          f'casting!')
        return False

    @try_report
    def _get_removable_limbs_set_from_asset_casting(self) -> list:
        self.logger.info('Getting removable_limbs from asset_casting...')
        removable_limb_types_set = []
        limb_to_prop = self._get_hook_constant('limb_to_prop_dict')
        assert isinstance(limb_to_prop, dict), ('Expected a LIMB_TO_PROP '
                                                f'dict, got: {limb_to_prop}.')

        for limb_type, props in limb_to_prop.items():
            self.logger.info(f'{get_(1)}- limb_type: {limb_type}, props: {props}')
            if props and self._has_a_prop_cast(props):
                self.logger.info(f'{get_(2)}needs a {limb_type}. Keeping '
                              f'{limb_type} limb.')
            else:
                self.logger.info(f'{get_(2)}adding limb_type: {limb_type} to the '
                              f'removable_limb_types_set...')
                removable_limb_types_set.append(limb_type)

        print(f'{get_(1)}removable_limb_types_set: ', removable_limb_types_set)
        print_list(removable_limb_types_set, 'removable_limb_types_set')
        return removable_limb_types_set
    # endregion
