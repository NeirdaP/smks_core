import pprint
from pathlib import Path

from smks_core.src.logging import LOGGER

from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.ui.enums import FileMode
from smks_core.src.pipe.config import DataTypesExtension
from smks_core.src.pipe.file_paths import get_incremented_file_path

from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.pymonk.core.maya.limb_hierarchy_tools import get_dict
from smks_core.src.python.json_tools import write_json_file


class _PymonkAssetController:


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





    def export_preset_from_asset_structure(self):
        """Export a new preset from current asset structure."""
        user_file_path = self.maya_controller.get_file_path_from_user(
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


