from pathlib import Path
from typing import Optional

from smks_core.src.exceptions import SelectionError
from smks_core.src.logging import LOGGER
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.ui.dialogs import FileMode
from smks_core.src.pipe.config import DataTypesExtension
from smks_core.src.pipe.file_paths import get_incremented_file_path
from smks_core.src.pymonk.core.directories import (
    get_guides_matrix_data_directory)
from smks_core.src.pymonk.core.exceptions.limbs.guides import NoGuidesError
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.guide_xforms import(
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
        user_file_path = self.maya_controller.get_user_file_path(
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

    def export_guides_matrix(
            self, auto: bool=False,
            ext: str=DataTypesExtension.GUIDES) -> Optional[Path]:
        """Export guides position"""
        directory = get_guides_matrix_data_directory(self.asset.data_directory,
                                                     self.asset.task_name)
        if auto:
            file_path = get_incremented_file_path(directory, ext)
        else:
            file_path = self.maya_controller.get_user_file_path(
                    FileMode.ANY_FILE, directory)
        LOGGER.info(f'file_path: {file_path}')
        # data = self.asset.get_guides_matrix(recursive=True)
        data = get_guides_matrices_recursive(self.asset.root)
        if not data:
            return None
        if write_json_file(data, file_path):
            return file_path

    @undoable
    def import_guide_joints_shape(self):
        """
        Import shape data from a json file.
        """
        user_file_path = self.get_user_file_path(
                self.guide_joints_shape_data_directory)
        LOGGER.info(f'user_file_path: {user_file_path}')
        _dict = get_ordered_dict_from_file(user_file_path)

        try:
            selection = self.maya_controller.selected_joints
        except SelectionError as e:
            LOGGER.info(f'Nothing selected. selection: {None}')
            selection = None

        try:
            self.asset.set_guide_joints_shape_data(shape_data_dict,
                                                   recursive=True,
                                                   selection=selection)
        except NoGuidesError as e:
            raise NoGuidesError(f'{str(e)}.\nPlease build all guides before '
                                f'importing guide joints shape data.')
        self.message('Guides joints shapes have been successfully updated.')

    @undoable
    def delete_asset_guides(self):
        """
        Delete all asset guides
        """
        self.asset.delete_all_guides()
        message = 'Delete asset guides complete'
        LOGGER.info(message)
        return message
