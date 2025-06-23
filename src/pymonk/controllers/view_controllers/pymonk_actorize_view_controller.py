from logging import Logger

from smks_core.src.logging import LOGGER
from smks_core.src.maya.decorators import undoable
from smks_core.src.pymonk.controllers.view_controllers.pymonk_view_controller\
    import PymonkViewController
from smks_core.src.pymonk.core.assets.asset import Asset

from smks_core.src.qt.decorators import show_error_dialog
from smks_core.src.qt.utils import get_user_confirm
from smks_core.src.pymonk.views.actorize_maya_widget import ActorizeMayaWidget
from smks_core.src.pymonk.controllers._decorators import log_time_and_status
from smks_core.src.pymonk.models.pymonk_editable_model import (
    PymonkEditableModel)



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

        view.set_directory_path(model.pipe.asset_data_directory)
        view.set_create_cog_state(model.create_cog)
        view.set_constrain_msh_grp_state(model.constrain_msh_grp)
        view.set_auto_backup_skin_weights_state(model.auto_backup)
    # endregion

    # region Public Methods
    def unactorize_msh_grp(self, asset: Asset):
        self.delete_asset_rig(asset)
        #
        # for builder in self.rig_builders:
        #     if hasattr(builder, 'actorize_msh_grp'):
        #         builder.unactorize_msh_grp()
        self.delete_asset_mod(asset)
        asset.unactorize_msh_grp()
        self.delete_asset_guides(asset)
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
