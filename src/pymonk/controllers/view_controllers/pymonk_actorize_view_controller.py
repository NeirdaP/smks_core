from logging import Logger
from pathlib import Path

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pipe.directories import get_custom_asset_data_directory
from smks_core.src.pipe.exceptions import (DirectoryError,
                                           NoAssetDataDirectoryError)
from smks_core.src.pymonk.controllers.view_controllers.pymonk_view_controller\
    import PymonkViewController

from smks_core.src.pymonk.views.actorize_maya_widget import ActorizeMayaWidget
from smks_core.src.pymonk.models.pymonk_editable_model import (
    PymonkEditableModel)
from smks_core.src.python.file_paths.getters import get_user_directory
from smks_core.src.qt.utils import get_user_confirm


class PymonkActorizeViewController(PymonkViewController):
    """
    Concern: Handling the glue between a simple view (Anim Tools/Actorize
    Dialog) and the Model
    """
    class ModesEnum:
        LIMBS = 'Limbs'
        GUIDES = 'Guides'
        ANIMS = 'Anims'

    def __init__(self, model: PymonkEditableModel, view: ActorizeMayaWidget,
                 logger: Logger):
        super().__init__(model, view, logger)

        self._signal_to_slot_dict = {
            # view.selected_asset_name_changed: None,
            view.create_asset_clicked: self.create_asset,
            view.delete_asset_clicked: self._delete_asset,
            view.rename_asset_clicked: self._rename_asset,

            view.constraint_msh_grp_changed: model.set_constrain_msh_grp,
            view.create_fly_changed: model.set_create_fly,
            view.create_cog_changed: model.set_create_cog,

            # ActorizeDialog
            view.actorize_clicked: self._actorize,
            view.create_asset_and_guides_clicked:
                self.create_asset_guides_and_msh_grp,
            view.build_rig_clicked: self._build_asset_rig,
            view.unactorize_clicked: self._unactorize,
        }

        asset_data_directory = self._get_asset_data_directory()

        view.set_directory_path(asset_data_directory)
        view.set_create_cog_state(model.create_cog)
        view.set_constrain_msh_grp_state(model.constrain_msh_grp)
        view.set_auto_backup_skin_weights_state(model.auto_backup)
    # endregion

    @property
    def model(self):
        return self.model

    @property
    def asset_data_directory(self):
        return self.asset.root.data_directory
    # region Public Methods

    #
    # @undoable
    # @show_error_dialog
    # @log_time_and_status
    # def delete_asset_limbs(self, asset: Asset):
    #     """
    #     Delete all children limbs of the root
    #     """
    #     message = ('You are about to delete all limbs from the scene and '
    #                'loose the asset structure.\nOnly the root limb will '
    #                'remain.\nDo you wish to continue?')
    #     if not get_user_confirm(message):
    #         cancel_message = 'Deletion cancelled by user.'
    #         LOGGER.warning(cancel_message)
    #         self._logger.warning(cancel_message)
    #         self._maya_view.message(cancel_message)
    #         return
    #
    #     self.show_progress_dialog()
    #
    #     self._view.progress_dialog.start(asset, asset.size * 4)
    #     LOGGER.info(f'self.protected_groups: '
    #                 f'{self._model.delete_protected_groups}')
    #     asset.delete_all_limbs(memory_locs=self._model.delete_memory_locs,
    #             protected_groups=self._model.delete_protected_groups)
    #     self._root_limb_models = []
    # endregion

    # region Private Methods
    def _store_custom_asset_data_directory_as_attr(self, directory: Path):
        """
        Store custom asset data directory inside a Maya custom str attribute.
        """
        self.asset.store_asset_data_directory(directory)

    def _get_alternative_asset_data_directory(self):
        asset_data_directory = self.asset_data_directory

        if asset_data_directory:
            return asset_data_directory

        try:
            print(f'Returning custom asset data directory...')
            asset_data_directory = get_custom_asset_data_directory()
        except Exception as e:
            print(f'{e}')
            print(f'Returning default user_path...')
            asset_data_directory = get_user_directory()

        if asset_data_directory is None:
            raise NoAssetDataDirectoryError('Expected an asset data '
                                            f'directory, got: '
                                            f'{asset_data_directory}.')
        user_choice = get_user_confirm(
                "No pipe asset could be identified. Would you like to "
                f"store: {asset_data_directory} as a root attribute?")
        if user_choice:
            self._store_custom_asset_data_directory_as_attr(
                    asset_data_directory)

    def _get_asset_data_directory(self):
        LOGGER.info('Setting asset data directory...')
        try:
            asset_data_directory = self.model.pipe.asset_data_directory
        except Exception as e:
            LOGGER.error(str(e))

            asset_data_directory = self._get_alternative_asset_data_directory()

        if not asset_data_directory:
            raise DirectoryError('Unable to define any asset data directory.')
        return asset_data_directory

    # endregion
