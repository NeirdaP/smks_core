import pprint
from pathlib import Path
from typing import List

from smks_core.logging import LOGGER
from smks_core.maya.decorators import undoable
from smks_core.pipe.config import DataTypesExtension
from smks_core.pipe.file_paths import get_incremented_file_path
from smks_core.pymonk.assets.maya.limbs.extended_maya_limb import (
    ExtendedMayaLimb)
from smks_core.pymonk.controllers._pymonk_sub_controllers_manager import (
    _PymonkSubControllersManager)
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.exceptions import ParentingError
from smks_core.python.json_tools import write_json_file


class _PymonkAssetController(_PymonkSubControllersManager):
    _CHILDREN_KEY = PymonkEnum.CHILDREN_KEY

    def __init__(self):
        super().__init__()

    @undoable
    def reparent_limb(self, limb, parent_limb):
        """
        parent given limb to new given parent_limb
        :param limb: limb to parent
        :type limb: PymelLimb
        :param parent_limb: new parent of limb
        :type parent_limb: PymelLimb
        """
        limb.set_parent(parent_limb)

    def export_asset_structure(self, auto=False,
                               ext=DataTypesExtension.ASSET_STRUCTURE) -> Path:
        """Export asset structure"""
        directory = self.pipe_controller.get_asset_structure_data_directory()
        if auto:
            file_path = get_incremented_file_path(directory, ext)
        else:
            file_path = self.maya_controller.get_user_file_path(False,
                                                                directory)
        LOGGER.info(f'file_path: {file_path}')
        data = self.asset.get_structure_dict(config=True)
        if write_json_file(data, file_path):
            return file_path

    def export_preset_from_asset_structure(self):
        """
        Export a new preset from current asset structure.
        """
        directory = self.pipe_controller.get_asset_structure_data_file_path()
        # user_file_path = self._get_asset_structure_export_file_path(load=False)
        user_file_path = self.maya_controller.get_user_file_path(False,
                                                                 directory)
        LOGGER.info(f'user_file_path: {user_file_path}')
        write_json_file(self.asset.get_structure_dict(config=False),
                        user_file_path)

    def print_asset_structure(self):
        """
        Print asset structure dict
        """
        pprint.pprint(self.asset.get_structure_dict(config=True))

    def _reset_all(self, asset):
        assert asset, f'Expected an asset, got: {asset}'
        all_asset_controllers = asset.recursive_child_anims
        self.maya_controller.reset_anim_controllers(all_asset_controllers)

        self.message(f'Reset {all_asset_controllers} controllers.')

    @staticmethod
    def _set_follower_limbs(selected_limbs: List[ExtendedMayaLimb]):
        """
        Set each selected limb as a follower of the last limb selected.
        """
        # selected_limb_models = self.model.limbs.get_selected_limb_models()
        if len(selected_limbs) < 2:
            raise ParentingError(f'Expected at least two limbs selected to '
                                 f'perform set_follower, got '
                                 f'{selected_limbs}.')
        leader = selected_limbs[-1]
        followers = selected_limbs[:-1]
        for follower in followers:
            leader.add_follower(follower)
