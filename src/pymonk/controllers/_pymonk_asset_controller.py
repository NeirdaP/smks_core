import pprint
from pathlib import Path
from typing import List

from smks_core.src.logging import LOGGER
from smks_core.src.logging.report import Report
from smks_core.src.maya.animation.pymel import reset_items_attrs
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.ui.dialogs import FileMode
from smks_core.src.pipe.config import DataTypesExtension
from smks_core.src.pipe.file_paths import get_incremented_file_path
from smks_core.src.pymonk.exceptions.limbs.hierarchy import ParentingError
from smks_core.src.pymonk.maya.maya_limb_models.get import get_limb_models
from smks_core.src.pymonk.maya.maya_limb_models.updater import \
    MayaLimbModelUpdater

from smks_core.src.pymonk.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.pymonk.maya.limb_hierarchy_tools import get_dict
from smks_core.src.python.json_tools import write_json_file


class _PymonkAssetController(object):
    # region Static Methods
    @staticmethod
    def _set_follower_limbs(selected_limbs: List[MayaLimb]):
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
    # endregion

    # region Public Methods
    @undoable
    def reparent_limb(self, limb: MayaLimb, parent_limb: MayaLimb):
        """
        parent given limb to new given parent_limb
        Args:
            limb: limb to parent
            parent_limb: new parent of limb
        """
        limb.set_parent(parent_limb)

    def get_asset_structure_file_path(self, auto: bool=False,
                                      ext=DataTypesExtension.ASSET_STRUCTURE):
        directory = self.asset_structure_data_directory
        if auto:
            return get_incremented_file_path(directory, ext)
        else:
            return self.maya_controller.get_user_file_path(FileMode.ANY_FILE,
                                                           directory)

    def export_asset_structure(self, auto=False,
                               ext=DataTypesExtension.ASSET_STRUCTURE) -> Path:
        """Export asset structure"""
        file_path = self.get_asset_structure_file_path(auto=auto)
        data = get_dict(self.asset.root, config=True)
        if write_json_file(data, file_path):
            return file_path

    def export_preset_from_asset_structure(self):
        """Export a new preset from current asset structure."""
        user_file_path = self.maya_controller.get_user_file_path(
                FileMode.ANY_FILE, self.asset_structure_data_directory)
        LOGGER.info(f'user_file_path: {user_file_path}')
        write_json_file(get_dict(self.asset.root, config=False),
                        user_file_path)

    def print_asset_structure(self):
        """
        Print asset structure dict
        """
        pprint.pprint(get_dict(self.asset.root, config=True))
    # endregion

    # region Private Methods
    def _reset_all(self, asset):
        assert asset, f'Expected an asset, got: {asset}'
        all_asset_controllers = asset.recursive_child_anims
        reset_items_attrs(all_asset_controllers)

        self.message(f'Reset {all_asset_controllers} controllers.')
    # endregion
