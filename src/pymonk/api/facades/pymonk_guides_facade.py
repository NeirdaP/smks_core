from pathlib import Path
from typing import Optional

from smks_core.src.exceptions import SelectionError
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.ui.enums import FileMode
from smks_core.src.pipe.config import DataTypesExtension
from smks_core.src.python.file_paths.versionning import \
    get_incremented_file_path
from smks_core.src.pymonk.core.asset_data_paths.directories import \
    get_guides_matrix_data_directory
from smks_core.src.pymonk.core.exceptions.limbs.guides import NoGuidesError
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.xforms import(
    get_guides_matrices_recursive)
from smks_core.src.python.json_tools import (get_ordered_dict_from_file,
                                             write_json_file)


class PymonkGuidesFacade:

    @undoable
    def import_guides_placement(self):
        """
        Import guides placement
        """
        directory = self.get_guides_matrix_data_file_path()
        user_file_path = self.maya_controller.get_file_path_from_user(
                FileMode.SINGLE_EXISTING_FILE, directory)
        LOGGER.info(f'user_file_path: {user_file_path}')
        try:
            selection = self.maya_controller.selected_transforms
        except SelectionError as e:
            selection = None
        self.import_guides_placement_from_file(user_file_path,
                                               selection=selection)

    @undoable
    def import_latest_guides_placement(self):
        """
        Import guides placement from the latest file
        """
        LOGGER.info('Importing latest guides placement...')
        file_path = self.get_guides_matrix_data_file_path()
        self.import_guides_placement_from_file(file_path)


    @undoable
    def import_guide_joints_shape(self):
        """
        Import shape data from a json file.
        """


    @undoable
    def delete_asset_guides(self):
        """
        Delete all asset guides
        """
        self.asset.delete_all_guides()
        message = 'Delete asset guides complete'
        LOGGER.info(message)
        return message
