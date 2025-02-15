from pathlib import Path

from smks_core.exceptions import SelectionError
from smks_core.logging import LOGGER
from smks_core.maya.decorators import undoable
from smks_core.pipe.config import DataTypesExtension
from smks_core.pipe.file_paths import get_incremented_file_path
from smks_core.pymonk.controllers._pymonk_asset_controller import (
    _PymonkAssetController)
from smks_core.pymonk.exceptions import NoGuidesError, NoShapeDataError
from smks_core.python.json_tools import (get_ordered_dict_from_file,
                                         write_json_file, )


class _PymonkGuidesController(_PymonkAssetController):
    @property
    def constraint_msh_grp(self):
        return False

    def _import_guides_placement_from_file(self, file_path, selection=None):
        """
        Import guides placement from file
        """
        LOGGER.info(f'file_path: {file_path}')
        guides_matrix_dict = get_ordered_dict_from_file(file_path)

        try:
            self.asset.set_guides_matrix(guides_matrix_dict, recursive=True,
                                         selection=selection)
        except NoGuidesError as e:
            raise NoGuidesError(f'{str(e)}.\nPlease build all guides before '
                                f'importing guides placement data.')
        self.message('Guides placements have been successfully imported.')

    @undoable
    def import_guides_placement(self):
        """
        Import guides placement
        """
        directory = self.pipe_controller.get_guides_matrix_data_file_path()
        user_file_path = self.maya_controller.get_user_file_path(True,
                                                                 directory)
        LOGGER.info(f'user_file_path: {user_file_path}')
        try:
            selection = self.maya_controller.selected_transforms
        except SelectionError as e:
            selection = None
        self._import_guides_placement_from_file(user_file_path,
                                                selection=selection)

    @undoable
    def import_latest_guides_placement(self):
        """
        Import guides placement from the latest file
        """
        LOGGER.info('Importing latest guides placement...')
        latest_file_path = self.pipe_controller.get_guides_matrix_data_file_path()
        LOGGER.info(f'latest_file_path: {latest_file_path}')
        self._import_guides_placement_from_file(latest_file_path)

    @undoable
    def lock_selected_guides(self):
        """
        Lock selected guides
        """
        selected_guides = self.maya_controller.selected_guides
        LOGGER.info(f'Locking {len(selected_guides)} selected guides...')
        for guide in selected_guides:
            self.asset.guide_builder.lock_guide(guide)

    @undoable
    def unlock_selected_guides(self):
        """
        Unlock selected guides
        """
        selected_guides = self.maya_controller.selected_guides
        selected_guide_locks = self.maya_controller.selected_guide_locks
        selected_guides.extend(self.maya_controller.get_guides_from_locks(
            selected_guide_locks))
        selected_guides = set(selected_guides)
        LOGGER.info(f'Unlocking {len(selected_guides)} selected guides...')
        for guide in selected_guides:
            self.asset.guide_builder.unlock_guide(guide)

    def export_guides_matrix(self, auto: bool=False,
                             ext: str=DataTypesExtension.GUIDES) -> Path:
        """Export guides position"""
        directory = self.pipe_controller.get_guides_matrix_data_directory()
        if auto:
            file_path = get_incremented_file_path(directory, ext)
        else:
            file_path = self.maya_controller.get_user_file_path(False,
                                                                directory)
        LOGGER.info(f'file_path: {file_path}')
        data = self.asset.get_guides_matrix(recursive=True)
        if write_json_file(data, file_path):
            return file_path

    def export_guide_joints_shape(self, auto: bool=False,
                                  ext: str=DataTypesExtension.SHAPES) -> Path:
        """
        Export guide_joints shape data into a json file
        Args:
            auto: if set to True, define an incremented file_path and export
            the custom anim shapes as a json file to this location.
            ext: file extension

        Returns: None
        """
        pipe = self.pipe_controller
        directory = pipe.get_guide_joints_shape_data_directory()
        if auto:
            file_path = get_incremented_file_path(directory, ext)
        else:
            file_path = self.maya_controller.get_user_file_path(False,
                                                                directory)
        LOGGER.info(f'file_path: {file_path}')
        shape_data = self.asset.get_guide_joints_shape_data(recursive=True)
        if not shape_data:
            raise NoShapeDataError(f'No shape_data to write for {self.asset}. '
                                   'File writing aborted.')
        if write_json_file(shape_data, file_path):
            return file_path

    def export_anims_shape(self, auto: bool=False,
                           ext: str=DataTypesExtension.SHAPES) -> Path:
        """
        Export guide_joints shape data into a json file
        Args:
            auto: if set to True, define an incremented file_path and export
            the custom anim shapes as a json file to this location.
            ext: file extension

        Returns: None
        """
        pipe = self.pipe_controller
        directory = pipe.get_anims_shape_data_directory()
        if auto:
            file_path = get_incremented_file_path(directory, ext)
        else:
            file_path = self.maya_controller.get_user_file_path(False,
                                                                directory)
        LOGGER.info(f'file_path: {file_path}')
        shape_data = self.asset.get_anims_shape_data(recursive=True)
        if not shape_data:
            raise NoShapeDataError(f'No shape_data to write for {self.asset}. '
                                   'File writing aborted.')
        if write_json_file(shape_data, file_path):
            return file_path

    @undoable
    def import_guide_joints_shape(self):
        """
        Import shape data from a json file.
        """
        directory = (
            self.pipe_controller.get_guide_joints_shape_data_file_path())
        user_file_path = self.maya_controller.get_user_file_path(True,
                                                                 directory)
        LOGGER.info(f'user_file_path: {user_file_path}')
        shape_data_dict = get_ordered_dict_from_file(user_file_path)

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
    def import_anims_shape(self):
        """
        Import shape data from a json file.
        """
        directory = self.pipe_controller.get_anims_shape_data_file_path()
        user_file_path = self.maya_controller.get_user_file_path(True,
                                                                 directory)
        LOGGER.info(f'user_file_path: {user_file_path}')
        shape_data_dict = get_ordered_dict_from_file(user_file_path)

        try:
            self.asset.set_anims_shape_data(shape_data_dict, recursive=True)
        except NoGuidesError as e:
            raise NoGuidesError(
                f'{str(e)}.\nPlease build all guides before '
                f'importing guide joints shape data.')
        self.message(
            'Guides joints shapes have been successfully updated.')

    @staticmethod
    @undoable
    def delete_limb_guides(limb):
        limb.delete_guides()

    @undoable
    def delete_asset_guides(self):
        """
        Delete all asset guides
        """
        self.asset.delete_all_guides()
        message = 'Delete asset guides complete'
        LOGGER.info(message)
        return message
