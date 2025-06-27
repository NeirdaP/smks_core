import os
from pathlib import Path

import pymel.core as pm
from maya import cmds
from pymel.core import Attribute

from smks_core.src.file.tools import get_constant_from_file_ast
from smks_core.src.logging.utils import get_
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.logging.report import Report

from smks_core.src.maya.nodes.attributes.add import add_attr
from smks_core.src.maya.nodes.attributes.enums import MayaAttributeType
from smks_core.src.maya.nodes.attributes.lock import lock_attributes
from smks_core.src.maya.rigging.reset_attributes import (get_reset_data_dict,
                                                         store_reset_data)
from smks_core.src.pymonk.core.assets.asset import Asset

from smks_core.src.python.decorators import try_report

from smks_core.src.pymonk.api.constants import LINEUP_SIZE_ATTR
from smks_core.src.pymonk.api.facades.pymonk_facade import PymonkFacade


class HookRigPatcher:
    def __init__(self, project_name: str, namespace: str=None, logger=LOGGER):
        """

        Args:
            project_name: e.g.: 'CCXI', 'JOBS'
            logger:
        """
        self._logger = logger
        self._report = Report('Patch', item_type='item')
        self._namespace = namespace if namespace else ''

        self._pymonk_facade = PymonkFacade()
        self._pymonk_asset: Asset = self.pymonk_facade.asset

        # private attributes (properties)
        self._hook_scripts_path = Path('M:', os.path.sep, 'KABARET_PROJECTS',
                                       project_name, 'COMMON_RESOURCES',
                                       'hook_scripts', 'VERSIONS')
        self._lineup_attr = self.maya_attr('position_anim.lineupSize')

        print(f'Printing with logger: {self.logger}')

        self.logger.info(f'self.log: {self.logger}')

        self.logger.info('-------------')

    # region Properties
    @property
    def hook_scripts_path(self):
        return self._hook_scripts_path

    @property
    def lineup_attr(self) -> Attribute:
        return self._lineup_attr

    @property
    def logger(self):
        return self._logger

    @property
    def report(self):
        return self._report

    @property
    def namespace(self):
        return self._namespace

    @property
    def msh_grp(self) -> str:
        return 'msh_grp'

    @property
    def pymonk_facade(self):
        return self._pymonk_facade

    @property
    def pymonk_asset(self):
        return self._pymonk_asset
    # endregion

    # region Public Methods
    def maya_attr(self, node_attr) -> Attribute:
        assert '.' in node_attr, 'Expected attr name including .'
        return pm.PyNode(f'{self.namespace}{node_attr}')

    @try_report
    def lock_limbs(self):
        """
        It is important to lock limbs before deleting guides, because guides
        influence the limb's position.
        """
        self.logger.info('Locking Limbs...')
        limbs_to_lock = pm.ls('*_limb', r=True, type='joint')
        if limbs_to_lock:
            # Make sure to disconnect eye_msh_grps first
            eye_msh_grps = pm.ls('?_eye_msh_grp', type='transform')
            if eye_msh_grps:
                for eye_msh_grp in eye_msh_grps:
                    eye_msh_grp.t.disconnect()
                    eye_msh_grp.r.disconnect()
                    eye_msh_grp.s.disconnect()

            pm.lockNode(limbs_to_lock, lock=False)
            self.logger.info(f'Locking {len(limbs_to_lock)} transforms...')
            for limb_model in limbs_to_lock:
                self.logger.info(f'Locking {limb_model}\'s attrs...')
                attrs = []
                for channel in 'trs':
                    for axis in 'xyz':
                        attrs.append(f'{limb_model}.{channel}{axis}')
                for attr in attrs:
                    try:
                        # print(f'Locking attr: {attr}...')
                        lock_attributes((attr,), lock=True)

                    except RuntimeError as e:
                        self.logger.error(f'{e}')
            pm.lockNode(limbs_to_lock, lock=True)

    def delete_guides_grp(self):
        self.lock_limbs()
        cmds.delete(cmds.ls('guides_grp', recursive=True))

    @try_report
    def lock_rig(self):
        self.logger.info('Locking Rig...')
        items_to_lock = pm.ls('*_null', '*_grp', '*_msh', '*Base', r=True,
                              type='transform')
        if items_to_lock:
            self.logger.info(f'Locking {len(items_to_lock)} transforms...')
            for transform in items_to_lock:
                self.logger.info(f'Locking {transform}\'s attrs...')
                attrs = []
                for channel in 'trs':
                    for axis in 'xyz':
                        attrs.append(f'{transform}.{channel}{axis}')
                for attr in attrs:
                    try:
                        # print(f'Locking attr: {attr}...')
                        lock_attributes((attr, ), lock=True)
                    except RuntimeError as e:
                        self.logger.error(f'{e}')

    @try_report
    def lock_lineup_size(self):
        """Lock the position_anim.lineup_size attribute."""
        self.logger.info('Locking lineup size...')
        lineup_attrs = pm.ls(f'{LINEUP_SIZE_ATTR}', r=True)
        assert len(lineup_attrs) == 1, ('Expected only one lineup attribute, '
                                        f'got: {lineup_attrs}.')
        lineup_attrs[0].set(lock=True)

    def apply_patch_stamp(self):
        self.logger.info('Applying patch stamp...')
        item = '|rig_root_grp'
        attr_name = 'patch_stamp'
        attr = add_attr(item, MayaAttributeType.STRING, attr_name)
        attr.set(f'Successfully applied {self.__class__.__name__}')

    @try_report
    def remove_skin_proxies(self):
        self.logger.info(f'Removing skin_proxies...')
        for item in cmds.ls('*skin_prox*'):
            try:
                self.logger.info(f'{get_(1)}Removing item: {item} ...')
                cmds.delete(item)
            except Exception as e:
                self.logger.warning(str(e))

    @try_report
    def set_lineup_size(self):
        size = self._get_size_value()
        self.logger.info(f'Setting lineup size to: {size} and locking it...')
        self.logger.info(f'{get_(1)}Setting {self.lineup_attr} to value: {size}.')
        self.lineup_attr.set(lock=False)
        self.lineup_attr.set(size, lock=True)

    def run(self):

        self.lock_rig()

        self.report.print_final_report()

        self.apply_patch_stamp()
    # endregion

    # region Private Methods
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

    def _get_hook_script(self, name: str):
        return Path(self.hook_scripts_path, f'{name}.VALID.py')

    def _get_hook_constant(self, name: str):
        hook_path = self._get_hook_script(name.lower())
        return get_constant_from_file_ast(hook_path, name.upper())
    # endregion
