from logging import Logger
from pathlib import Path
from typing import List, Optional

from smks_core.src.exceptions import SelectionError
from smks_core.src.logging import LOGGER
from smks_core.src.logging.report import Report
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.facades.maya_scene_facade import MayaSceneFacade
from smks_core.src.maya.facades.maya_view_facade import MayaViewFacade
from smks_core.src.maya.nodes.xforms.change_shape import set_items_shape_data
from smks_core.src.maya.pymel_scene import get_selected_joints
from smks_core.src.maya.ui.dialogs import (get_existing_file_path_from_user,
                                           get_file_path_from_user)
from smks_core.src.maya.ui.enums import FileMode
from smks_core.src.maya.ui.panels import close_node_editor_windows
from smks_core.src.pipe.config import DataTypesExtension
from smks_core.src.pipe.file_paths import get_incremented_file_path
from smks_core.src.pymonk.api.facades.pymonk_facade import PymonkFacade
from smks_core.src.pymonk.core.assets.asset import Asset

from smks_core.src.pymonk.core.exceptions.limbs.guides import (
    ExistingGuidesError, NoGuidesError)
from smks_core.src.pymonk.core.maya.limb_guide_tools import delete_limb_guides
from smks_core.src.pymonk.core.maya.limb_part_tools.guide_joints.get import \
    get_selected_guide_joints
from smks_core.src.pymonk.core.maya.limb_part_tools.guide_joints.\
    guide_joint_shapes import (get_guide_joints_shape_data)
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.guide_locks import (
    lock_guides, unlock_guides)
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.guide_xforms import (
    get_guides_matrices_recursive, get_guide_joints_recursive)
from smks_core.src.pymonk.core.maya.limb_part_tools.limb_build_tools import (
    build_all_guides_and_set_dimensions, import_guides_placement_from_file)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.pymonk.core.utils import get_shape_data_export_file_path
from smks_core.src.pymonk.models.pymonk_editable_model import (
    PymonkEditableModel)
from smks_core.src.python.environments import get_current_user
from smks_core.src.python.json_tools import (get_ordered_dict_from_file,
                                             write_json_file)
from smks_core.src.qt.decorators import show_error_dialog
from smks_core.src.qt.dialogs.confirm_dialog import ConfirmDialog
from smks_core.src.pymonk.views.actorize_window import ActorizeWindow
from smks_core.src.pymonk.controllers._decorators import log_time_and_status



class _PymonkViewGuidesController:
    """
    Concern: Provide a view related api to handle guides
    """

    def __init__(self,
                 model: PymonkEditableModel,
                 view: ActorizeWindow,
                 report: Report,
                 logger: Logger):
        self._model = model
        self._view = view
        self._report = report
        self._logger = logger

        self._pymonk_facade = PymonkFacade()
        self._maya_scene = MayaSceneFacade()
        self._maya_view = MayaViewFacade()

        # not appropriate in a facade since it requires to pass the view
        # self._progress_dialog = ProgressOverviewDialog('Pymonk Log', view)

    # region Properties
    @property
    def _progress_dialog(self):
        return self._view.progress_dialog

    @property
    def data_directory(self):
        return self._model.pipe.asset_data_directory

    @property
    def task_name(self):
        return self._model.pipe.task_name

    @property
    def guides_matrix_data_directory(self):
        return self._model.pipe.guides_matrix_data_directory

    @property
    def guide_joints_shape_data_directory(self):
        return self._model.pipe.guide_joints_shape_data_directory

    @property
    def latest_guides_matrix_data_file_path(self):
        return self._model.pipe.latest_guides_matrix_data_file_path

    @property
    def user(self):
        return get_current_user()

    @property
    def selected_guide_joints(self):
        return get_selected_guide_joints()
    # endregion

    # region Public Methods
    @show_error_dialog
    def build_all_guides(self, asset: Asset, height, size):
        build_all_guides_and_set_dimensions(asset, height, size)

    @undoable
    @log_time_and_status
    def import_latest_guides_placement(self, asset: Asset, selection=None):
        """
        Import guides placement from the latest file
        """
        file_path = self.latest_guides_matrix_data_file_path
        self._logger.info(f'file_path: {file_path}')
        import_guides_placement_from_file(asset, file_path,
                                          selection=selection)
        self._maya_view.message('Guides placements have been successfully '
                                'imported.')

    @undoable
    @show_error_dialog
    def create_or_rebuild_guides_on_limbs(self, limbs: List[MayaLimb]):
        """
        Create given limb's guide
        """
        for limb in limbs:
            try:
                limb.build_guides(recursive=False)
            except ExistingGuidesError as e:
                # If an ExistingGuidesError occurs, ask user if rebuild is
                # wanted
                dialog = ConfirmDialog(
                        f'{e}.\nWould you like to rebuild them?')
                if dialog.exec_():
                    # If yes, delete guides then run create function
                    # limb.delete_guides(recursive=False)
                    delete_limb_guides(limb)  # only on a specific limb

                    # limb.build_guides(recursive=False)
                    build_limb_guides(limb)  # to implement?
                else:
                    # Otherwise, raise the error
                    raise e

    @show_error_dialog
    def import_guides_placement(self, asset: Asset):
        """
        Import Guides Placement
        """
        user_file_path = get_existing_file_path_from_user(
                self.guides_matrix_data_directory)
        self._logger.info(f'user_file_path: {user_file_path}')
        try:
            selection = self._maya_scene.selected_transforms
        except SelectionError as e:
            selection = None
        import_guides_placement_from_file(asset, user_file_path,
                                          selection=selection)

    @undoable
    @show_error_dialog
    def lock_guides(self, guide_names: List[str], guide_locks_grp):
        """
        Lock Selected Guides
        """
        lock_guides(guide_names, guide_locks_grp)

    @undoable
    @show_error_dialog
    def unlock_guides(self, guides):
        """
        Unlock selected guides
        """
        LOGGER.info(f'Unlocking {len(guides)} guides...')
        # for guide in selected_guides:
        #     self.asset.guide_builder.unlock_guide(guide)  # TODO - FIX
        unlock_guides(guides)

    @show_error_dialog
    @log_time_and_status
    def export_guides_matrix(self, asset: Asset, auto: bool=False,
                             ext: str=DataTypesExtension.GUIDES):
        """
        Export Guides Placement
        """
        self._progress_dialog.start(asset, asset.size)
        file_path = self._export_guides_matrix(asset, auto=auto, ext=ext)
        self._logger.info(f'Guides matrix exported at: {file_path}')

    @show_error_dialog
    @log_time_and_status
    def export_guide_joints_shape(self, asset: Asset):
        """
        Export Guide Joints Shape
        """
        self._progress_dialog.start(asset, asset.size)
        try:
            shape_data = get_guide_joints_shape_data(asset.root,
                                                     recursive=True)
            if not shape_data:
                self._logger.info('No data to export.')
                return

            path = get_shape_data_export_file_path(
                    data_directory=self.guide_joints_shape_data_directory,
                    auto=self._model.auto_backup)
            if path is None:
                self._logger.warning('guide joints shape import cancelled by '
                                     f'{self.user}.')
                return

            if write_json_file(shape_data, path):
                self._logger.info(f'Guide joints shape exported at: {path}')
        except Exception as e:
            self._logger.warning(str(e))

    @show_error_dialog
    @log_time_and_status
    def import_guide_joints_shape(self, asset: Asset):
        """
        Import Guide Joints Shape
        """
        path = get_existing_file_path_from_user(
                self.guide_joints_shape_data_directory)
        if path is None:
            self._logger.warning('guide joints shape import cancelled by '
                                 f'{self.user}.')
            return

        shape_data = get_ordered_dict_from_file(path)
        try:
            # asset.set_guide_joints_shape_data(shape_data_dict, recursive=True,
            #                                   selection=selection)
            guide_joints = self._get_filtered_guide_joints(asset)
            set_items_shape_data(guide_joints, shape_data)
        except NoGuidesError as e:
            raise NoGuidesError(f'{str(e)}.\nPlease build all guides before '
                                f'importing guide joints shape data.')
        self._maya_view.message('Guides joints shapes have been successfully '
                                'updated.')

    def set_guides_mode(self, asset: Asset):
        """Set asset's guides mode and display a message in Maya UI."""
        asset.set_guides_mode()
        self._maya_view.message('Guides mode')
        # self.maya_controller.set_maya_to_guides_mode()
    # endregion

    # region Private Methods
    def _get_filtered_guide_joints(self, asset):
        asset_guide_joints = get_guide_joints_recursive(asset.root)
        selected_guide_joints = self.selected_guide_joints
        if not selected_guide_joints:
            return asset_guide_joints
        return [_ for _ in asset_guide_joints if _ in selected_guide_joints]

    @undoable
    @log_time_and_status
    def build_asset_guides(self, asset: Asset):
        """
        Create asset guides for every limb of the asset.
        """
        close_node_editor_windows()
        self._progress_dialog.start(asset, asset.size)
        asset.build_all_guides()
        self.import_latest_guides_placement(asset)

    def _export_guides_matrix(
            self, asset: Asset, auto: bool=False,
            ext: str=DataTypesExtension.GUIDES) -> Optional[Path]:
        """Export guides position"""
        directory = self.guides_matrix_data_directory
        if auto:
            file_path = get_incremented_file_path(directory, ext)
        else:
            file_path = get_file_path_from_user(FileMode.ANY_FILE, directory)
        LOGGER.info(f'file_path: {file_path}')
        # data = self.asset.get_guides_matrix(recursive=True)
        data = get_guides_matrices_recursive(asset.root)
        if not data:
            return None
        if write_json_file(data, file_path):
            return file_path


    # endregion
