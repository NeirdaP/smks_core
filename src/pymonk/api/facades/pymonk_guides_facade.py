import pprint
from collections import OrderedDict
from pathlib import Path
from typing import Optional

from smks_core.src.exceptions import SelectionError
from smks_core.src.logging import LOGGER
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.ui.dialogs import FileMode
from smks_core.src.pipe.config import DataTypesExtension
from smks_core.src.pipe.file_paths import get_incremented_file_path
from smks_core.src.pymonk.core.directories import (
    get_guides_matrix_data_directory, get_guide_joints_shape_data_directory,
    get_anims_shape_data_directory)
from smks_core.src.pymonk.core.exceptions.limbs.guides import NoGuidesError
from smks_core.src.pymonk.core.exceptions.shapes import NoShapeDataError
from smks_core.src.pymonk.core.maya.limb_part_tools.guide_joints.\
    guide_joint_attributes import restore_guide_joints_radius
from smks_core.src.pymonk.core.maya.limb_part_tools.guide_joints.\
    guide_joint_shapes import get_guide_joints_shape_data
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.guide_xforms import(
    get_guides_matrices_recursive, restore_guides_placement)
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.guide_locks import (
    lock_guides, unlock_guides, get_guides_from_locks)
from smks_core.src.python.dicts import get_filtered_dict
from smks_core.src.python.json_tools import (get_ordered_dict_from_file,
                                             write_json_file)
from smks_core.src.linguistics.english.tools import print_list
from smks_core.src.python.object_types import check_type


class PymonkGuidesFacade:

    @property
    def constraint_msh_grp(self):
        raise DeprecationWarning('Use model data instead')
        return False

    def print_guides_matrix_dict(self):
        """
        Print guides matrix dict
        """
        # pprint.pprint(self.asset.get_guides_matrix())
        pprint.pprint(self.asset.root.get_guides_matrices(recursive=True))

    def import_guides_placement_from_file(self, file_path, selection=None):
        """
        Import guides placement from file
        """
        LOGGER.info(f'file_path: {file_path}')
        matrix_dict = get_ordered_dict_from_file(file_path)
        check_type(matrix_dict, (dict, OrderedDict))

        try:
            guides = self.asset.get_guides()
            guide_joints = self.asset.get_guide_joints()
        except NoGuidesError as e:
            raise NoGuidesError(f'{str(e)}.\nPlease build all guides before '
                                f'importing guides placement data.')
        if selection:
            guides = [_ for _ in guides if _ in selection]
            guide_joints = [_ for _ in guide_joints if _ in selection]
            # reduce dict size for performances optimisation
            matrix_dict = get_filtered_dict(matrix_dict, guides + guide_joints)

        print_list(guides, 'guides')
        print_list(guide_joints, 'guide_joints')
        restore_guides_placement(guides, matrix_dict)
        restore_guide_joints_radius(guide_joints, matrix_dict)

        self.message('Guides placements have been successfully imported.')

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

    @undoable
    def lock_selected_guides(self):
        lock_guides(self.maya_controller.selected_guide_names,
                    f'{self.asset.root.guide_locks_grp}')

    @undoable
    def unlock_selected_guides(self):
        """
        Unlock selected guides
        """
        selected_guides = self.maya_controller.selected_guides
        selected_guide_locks = self.maya_controller.selected_guide_locks
        selected_guides.extend(get_guides_from_locks(selected_guide_locks))
        selected_guides = [f'{_}' for _ in set(selected_guides)]
        LOGGER.info(f'Unlocking {len(selected_guides)} selected guides...')
        # for guide in selected_guides:
        #     self.asset.guide_builder.unlock_guide(guide)  # TODO - FIX
        unlock_guides(selected_guides)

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
        directory = get_guide_joints_shape_data_directory(
                self.asset.data_directory, self.asset.task_name)
        if auto:
            file_path = get_incremented_file_path(
                    self.guide_joints_shape_data_directory, ext)
        else:
            file_path = self.maya_controller.get_user_file_path(
                    FileMode.ANY_FILE, directory)
        LOGGER.info(f'file_path: {file_path}')
        asset = self.asset
        shape_data = get_guide_joints_shape_data(asset.root, recursive=True)
        if not shape_data:
            raise NoShapeDataError(f'No shape_data to write for {asset}. File '
                                   f'writing aborted.')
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
        directory = get_anims_shape_data_directory(self.asset.data_directory,
                                                   self.asset.task_name)
        if auto:
            file_path = get_incremented_file_path(directory, ext)
        else:
            file_path = self.maya_controller.get_user_file_path(
                    FileMode.ANY_FILE, directory)
        LOGGER.info(f'file_path: {file_path}')
        shape_data = self.get_anims_shape_data(recursive=True)  # TODO - FIX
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
    def import_anims_shape(self):
        """
        Import shape data from a json file.
        """
        path = self.get_user_file_path(self.anim_shape_data_directory)
        LOGGER.info(f'path: {path}')
        shape_data_dict = get_ordered_dict_from_file(path)

        try:
            self.asset.set_anims_shape_data(shape_data_dict, recursive=True)  # TODO - FIX
        except NoGuidesError as e:
            raise NoGuidesError(
                f'{str(e)}.\nPlease build all guides before '
                f'importing guide joints shape data.')
        self.message(
            'Guides joints shapes have been successfully updated.')

    @staticmethod
    @undoable
    def delete_limb_guides(limb):
        limb.guides.delete()

    @undoable
    def delete_asset_guides(self):
        """
        Delete all asset guides
        """
        self.asset.delete_all_guides()
        message = 'Delete asset guides complete'
        LOGGER.info(message)
        return message
