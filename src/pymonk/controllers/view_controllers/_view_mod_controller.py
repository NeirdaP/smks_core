from logging import Logger

from smks_core.src.logging.report import Report
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.facades.maya_view_facade import MayaViewFacade
from smks_core.src.maya.ui.panels import close_node_editor_windows
from smks_core.src.pymonk.core.assets.asset import Asset
from smks_core.src.pymonk.core.exceptions.builders import ExistingModError
from smks_core.src.python.time import measure_elapsed_time
from smks_core.src.qt.utils import get_user_confirm
from smks_core.src.pymonk.views.actorize.actorize_dialog import ActorizeDialog

from smks_core.src.pymonk.controllers._decorators import (
    log_time_and_status)
from smks_core.src.qt.decorators import show_error_dialog


class _PymonkViewModController:
    """
    Concerns:
    - wrap orders sent to the asset to update the progress dialog
    """

    def __init__(self,
                 view: ActorizeDialog,
                 report: Report,
                 logger: Logger):
        self._view = view
        self._logger = logger
        self._report = report
        self._maya_view = MayaViewFacade()

    @property
    def _progress_dialog(self):
        return self._view.progress_dialog

    # region Public Methods
    @measure_elapsed_time
    @undoable
    @show_error_dialog
    def build_or_rebuild_asset_mod(self, asset: Asset):
        """
        Create or rebuild asset rig for every limb of the asset.
        """
        try:
            self._build_asset_mod(asset=asset)
        except ExistingModError as e:
            rebuild = get_user_confirm(f'{e}\nWould you like to rebuild them?')
            if rebuild:
                self.delete_asset_mod(asset)
                self._build_asset_mod(asset, rebuild=True)
            else:
                self._report.print_final_report()
                raise e

    def build_all_mod(self, asset, selected_transforms):
        self._build_asset_mod(asset)
        asset.add_msh_grp_content(selected_transforms)

    @log_time_and_status
    def delete_asset_mod(self, asset):
        """Delete the mod for every limb of the asset"""
        self._progress_dialog.start(asset, asset.size * 2)
        asset.delete_all_mod()
    # endregion

    # region Private Methods
    @log_time_and_status
    def _build_asset_mod(self, asset, rebuild=False):
        """
        - Build the mod geometries for every limb of the asset (you need to
        create an asset and build its guides first).
        """
        # particle = 're -' if rebuild else ''
        close_node_editor_windows()
        # LOGGER.flush_log_file()
        self._view.progress_dialog.start(asset, asset.size)
        asset.build_all_mod()

        # self.log.info(f'Asset Mod has been successfully {particle}built.')
    # endregion