import pprint
from logging import Logger
from typing import List

from smks_core.src.logging import LOGGER
from smks_core.src.logging.report import Report
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.facades.maya_scene_facade import MayaSceneFacade
from smks_core.src.maya.facades.maya_view_facade import MayaViewFacade
from smks_core.src.maya.facades.rigging_facade import MayaRiggingFacade
from smks_core.src.maya.nodes.xforms.utils import (
    get_height_and_size_from_items)
from smks_core.src.maya.ui.panels import close_node_editor_windows
from smks_core.src.pymonk.api.facades.assets_facade import AssetsFacade
from smks_core.src.pymonk.core.asset_structures.asset_structure import (
    AssetStructure)
from smks_core.src.pymonk.core.asset_structures.utils import (
    get_asset_structure_names, get_asset_structure_from_name)
from smks_core.src.pymonk.core.assets.asset import Asset
from smks_core.src.pymonk.core.exceptions.limbs.guides import (
    ExistingGuidesError)
from smks_core.src.pymonk.core.maya.limb_hierarchy_tools import (
    get_children_limbs, get_dict)
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.guide_locks import (
    get_guides_from_locks, get_selected_guide_locks)
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.guide_xforms import(
    get_guides_matrices_recursive)
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.utils import (
    get_selected_guides)
from smks_core.src.pymonk.views.utils import get_asset_structure_from_user
from smks_core.src.python.observer_pattern import connect_signals_to_slots
from smks_core.src.qt.decorators import show_error_dialog
from smks_core.src.qt.dialogs.confirm_dialog import ConfirmDialog
from smks_core.src.qt.exceptions import UserCancelledWarning
from smks_core.src.qt.utils import get_user_confirm
from smks_core.src.pymonk.views.actorize.actorize_dialog import ActorizeDialog
from smks_core.src.pymonk.controllers._decorators import (
    log_exception, log_time_and_status)
from smks_core.src.pymonk.controllers.view_controllers._pymonk_view_anim_facade import _PymonkViewAnimFacade
from smks_core.src.pymonk.controllers.view_controllers._view_asset_controller import _PymonkViewAssetController
from smks_core.src.pymonk.controllers.view_controllers._view_guides_controller import _PymonkViewGuidesController
from smks_core.src.pymonk.controllers.view_controllers._view_mod_controller import _PymonkViewModController
from smks_core.src.pymonk.controllers.view_controllers._view_rig_controller import _PymonkViewRigController
from smks_core.src.pymonk.models.pymonk_editable_model import (
    PymonkEditableModel)
from supa.lib.py_tools.shared_controllers.skin_view_controller import (
    SkinViewController)


class PymonkViewController:
    """
    Concern: Handling the glue between a simple view (Anim Tools/Actorize
    Dialog) and the Model
    """
    class ModesEnum:
        LIMBS = 'Limbs'
        GUIDES = 'Guides'
        ANIMS = 'Anims'

    def __init__(self, model: PymonkEditableModel, view: ActorizeDialog,
                 logger: Logger):
        self._model = model
        self._view = view
        self._logger = logger

        # Services
        self._report = Report('Auto-rig', item_type='limb')

        # Controllers
        self._asset_controller = _PymonkViewAssetController(model, view,
                                                            logger)
        self._guides = _PymonkViewGuidesController(model, view, self._report,
                                                   logger)
        self._mod = _PymonkViewModController(view, self._report, logger)
        self._rig = _PymonkViewRigController(model, view, self._report, logger)

        self._skin_controller = SkinViewController(model.skin, view)

        # Facades
        self._assets_facade = AssetsFacade()
        self._maya_scene = MayaSceneFacade()
        self._maya_view = MayaViewFacade()
        self._rigging_facade = MayaRiggingFacade()

        # Wrappers
        self._anim = _PymonkViewAnimFacade()  # unused

        self.modes = (self.ModesEnum.LIMBS, self.ModesEnum.GUIDES,
                      self.ModesEnum.ANIMS)

        self.mode_callbacks = {self.ModesEnum.LIMBS: self.set_limbs_mode,
                               self.ModesEnum.GUIDES: self.set_guides_mode,
                               self.ModesEnum.ANIMS: self.set_animation_mode}

        self._signal_to_slot_dict = {
            # view.selected_asset_name_changed: None,
            view.create_asset_clicked: self.create_asset,
            view.delete_asset_clicked: self._delete_asset,
            view.rename_asset_clicked: self._rename_asset,

            view.constraint_msh_grp_changed: model.set_constraint_msh_grp,
            view.create_fly_changed: model.set_create_fly,
            view.create_cog_changed: model.set_create_cog,

            # ActorizeDialog
            view.actorize_clicked: self._actorize,
            view.create_asset_and_guides_clicked:
                self.create_asset_guides_and_msh_grp,
            view.build_rig_clicked: self._build_asset_rig,
            view.unactorize_clicked: self._unactorize,
        }

        view.set_directory_path(self._model.pipe.asset_data_directory)

    @property
    def signal_to_slot_dict(self):
        return self._signal_to_slot_dict

    @property
    def skin_controller(self):
        return self._skin_controller

    @property
    def _progress_dialog(self):
        return self._view.progress_dialog

    @property
    def asset(self):
        return self._assets_facade.asset

    @property
    def data_directory(self):
        if self.asset is None:
            return None
        return self.asset.data_directory

    @property
    def task_name(self):
        if self.asset is None:
            return None
        return self.asset.task_name

    @property
    def selected_transforms(self):
        return self._maya_scene.selected_transforms

    @property
    def selected_guides(self):
        return get_selected_guides()

    @property
    def selected_guide_locks(self):
        return get_selected_guide_locks()

    @property
    def selected_guide_names(self) -> List[str]:
        return [str(_) for _ in self.selected_guides]
    # endregion

    # region Public Methods
    def show_view(self):
        self._view.show()

    def initialize(self):
        connect_signals_to_slots(self._signal_to_slot_dict)
        self.show_view()

    def create_asset(self):
        return self._asset_controller.create_asset()

    def rename_asset(self, asset):
        return self._asset_controller.rename_asset(asset)

    def delete_asset(self, asset):
        self._asset_controller.delete_asset(asset)

    def show_progress_dialog(self, title: str=None):
        if title:
            self._logger.info(f'\n{title}')
        self._view.show_progress_dialog()

    def select_and_apply_preset(self, asset: Asset):
        """
        Apply an asset preset like biped, quadruped insect or arachnid to the
        current asset.
        """
        self._select_and_apply_preset(asset)

    def mirror_asset_limbs(self, asset: Asset):
        """
        Mirror all sided limbs that should be mirrored
        """
        self._asset_controller.mirror_asset_limbs(asset)

    def import_asset_structure(self, asset: Asset):
        """
        Import Asset Structure from a json file that will replace current
        limbs' configuration.
        """
        self._asset_controller.import_asset_structure(asset)

    def export_asset_structure(self, asset: Asset):
        """
        Import Asset Structure from a json file that will replace current
        limbs' configuration.
        """
        self._asset_controller.export_asset_structure(asset)

    @show_error_dialog
    def export_guides_matrix(self, asset: Asset):
        self._guides.export_guides_matrix(asset)

    @show_error_dialog
    def import_guides_placement(self, asset: Asset):
        self._guides.import_guides_placement(asset)

    @show_error_dialog
    def export_guide_joints_shape(self, asset: Asset):
        self._guides.export_guide_joints_shape(asset)

    @show_error_dialog
    def import_guide_joints_shape(self, asset: Asset):
        self._guides.import_guide_joints_shape(asset)

    @show_error_dialog
    def export_anims_shape(self, asset: Asset):
        self._rig.export_anims_shape(asset)

    @show_error_dialog
    def import_anims_shape(self, asset: Asset):
        self._rig.import_anims_shape(asset)

    def import_skin_weight_on_selected(self):
        """
        Import skin weights from all the selected deformable items into a
        corresponding Json file.
        Note: Shapeless transforms such as groups will be Automatically
        ignored.
        """
        # self.skin_controller.import_skin_weight_on_selected()
        self._rigging_facade.import_skin_weight_on_selected()

    def export_skin_weights_from_selected(self):
        """
        Export skin weights from all the selected deformable items to a
        corresponding Json file.
        Note: Shapeless transforms such as groups will be Automatically
        ignored.
        """
        # self.skin_controller.export_skin_weights_from_selected()
        self._rigging_facade.export_skin_weights_from_selected()

    @undoable
    @show_error_dialog
    def actorize(self, asset):
        """
        Run a complete actorize:
        - Ask for an asset name and then use it to create a new Pymonk Asset
        - Build Asset Guides
        - Build Asset Mod (creates msh_grp only)
        - Parent Selected items to the msh_grp
        - Build the rig controllers for every limb of the asset
        """
        self.show_progress_dialog('actorize')
        self._logger.info('Actorizing asset')
        self._create_sized_asset_guides_and_msh_grp_from_selection()
        self._rig.build_asset_rig(asset)

    @undoable
    @show_error_dialog
    def build_asset_rig(self, asset):
        """
        - Build the rig controllers for every limb of the asset
        - constrain the msh_grp to the fly anim controller (optional).
    (you need to create an asset and build its guides first).
        """
        self._rig.build_asset_rig(asset)

    def build_or_rebuild_rig(self, asset):
        """
        Create or rebuild asset rig for every limb of the asset.
        """
        self._rig.build_or_rebuild_asset_rig(asset)

    def build_or_rebuild_asset_mod(self, asset):
        """
        Create or rebuild asset mod for every limb of the asset.
        """
        self._mod.build_or_rebuild_asset_mod(asset)

    @undoable
    def delete_asset_limbs(self, asset):
        """
        Delete all children limbs of the root
        """
        self._delete_asset_limbs(asset)

    def delete_asset_mod(self, asset):
        self._mod.delete_asset_mod(asset)

    def unactorize_msh_grp(self, asset):
        asset.build_all_rig()
        for builder in self.rig_builders:
            if hasattr(builder, 'actorize_msh_grp'):
                builder.unactorize_msh_grp()

    def unactorize(self, asset):
        """
        Remove all controllers, guides, mod and limbs that had previously
        been generated by the Pymonk for the scene's Asset (if any limbs are
        found).
        """
        if not asset:
            self._maya_view.message('No asset could be found in the scene.')
            return
        self.unactorize_msh_grp(asset)
        self.delete_asset_limbs(asset)

    def set_view_title_from_root_limb_model_index(self, index):
        """TODO - Remove"""
        raise DeprecationWarning('Deprecated method')
    #     # if not asset_namespaces:
    #     #     return
    #     # asset_namespace = asset_namespaces[index]
    #     # # self.view.setWindowTitle(asset_namespace)
    #     # self.set_view_title(asset_namespace)
    #     pass

    def set_view_title(self, text: str):
        self._view.setWindowTitle(text)

    @undoable
    @show_error_dialog
    @log_exception
    @log_time_and_status
    def create_asset_guides_and_msh_grp(self):
        """
        Run a half actorize:
        - Ask for an asset name and then use it to create a new Pymonk Asset
        - Build Asset Guides
        - Build Asset Mod (msh_grp only)
        - Parent Selected items to the msh_grp

        Use it if you need:
            - to replace the fly guide
            - to adjust the guide controllers size
        (Don't forget to build the final rig when done)
        """
        self.show_progress_dialog()
        self._create_sized_asset_guides_and_msh_grp_from_selection()

    def set_mode(self, index):
        mode_label = self.modes[index]
        callback = self.mode_callbacks.get(mode_label)
        callback()

    @undoable
    @show_error_dialog
    @log_time_and_status
    def build_or_rebuild_asset_guides(self, asset):
        """
        Create or rebuild asset guides for every limb of the asset.
        """
        try:
            self._view.progress_dialog.start(asset, asset.size)
            self._guides.build_asset_guides(asset=asset)
            self._logger.info(f'Asset Guides have been successfully built.')
        except ExistingGuidesError as e:
            self._logger.warning(str(e))
            self._view.progress_dialog.start(asset, asset.size)
            self._logger.info(f'Asking user for a rebuild.')
            rebuild = get_user_confirm(f'{e}\nWould you like to rebuild them?')
            if rebuild:
                self._view.progress_dialog.start(asset, asset.size * 2)
                self._delete_asset_guides(asset=asset)
                self._guides.build_asset_guides(asset=asset)
            else:
                self._logger.warning('Asset guides re-building interrupted.')
                raise e

    @show_error_dialog
    def delete_asset_guides(self, asset):
        """
        Delete asset guides for every limb of the asset.
        """
        dialog = ConfirmDialog('Do you really want to delete all the guides?')
        if dialog.exec_():
            self._delete_asset_guides(asset)

    @undoable
    @show_error_dialog
    def mirror_limb_guides_with_custom_shapes(self):
        for target_limb in self._model.limbs.target_limbs:
            target_limb.mirror_guides(from_side=self._model.from_side,
                                      mirror_vector=self._model.mirror_vector,
                                      custom_shapes=True)
            # asset_controller.mirror_limb_guides(target_limb,
            #                                          custom_shapes=True)

    @undoable
    @show_error_dialog
    def mirror_asset_guides(self, asset):
        self._view.progress_dialog.start(asset, asset.size)
        asset.mirror_all_guides(from_side=self._model.from_side,
                                mirror_vector=self._model.mirror_vector,
                                custom_shapes=False)
        self._logger.info('Asset Guides have been successfully mirrored.')
        # root = self.root_limb_model
        # asset_controller.recursive_mirror_limb_guides(
        #     root, from_side=SupaSide.LEFT, mirror_vector=(-1, 1, 1),
        #     custom_shapes=False)

    @undoable
    @show_error_dialog
    def mirror_asset_guides_with_custom_shapes(self, asset: Asset):
        self._view.progress_dialog.start(asset, asset.size)
        asset.mirror_all_guides(from_side=self._model.from_side,
                                mirror_vector=self._model.mirror_vector,
                                custom_shapes=True)
        self._logger.info('Asset Guides have been successfully mirrored.')
        # root = self.root_limb_model
        # asset_controller.recursive_mirror_limb_guides(
        #     root, from_side=SupaSide.LEFT, mirror_vector=(-1, 1, 1),
        #     custom_shapes=True)

    @undoable
    @show_error_dialog
    def build_or_rebuild_asset_rig(self, asset: Asset):
        """
        Create or rebuild asset rig for every limb of the asset.
        """
        self._rig.build_or_rebuild_asset_rig(asset)

    def delete_asset_rig(self, asset: Asset):
        """
        Delete the rig for every limb of the asset
        """
        self._rig.delete_asset_rig(asset)

    @undoable
    @show_error_dialog
    @log_time_and_status
    def delete_asset_limbs(self, asset: Asset):
        """
        Delete all children limbs of the root
        """
        message = ('You are about to delete all limbs from the scene and '
                   'loose the asset structure.\nOnly the root limb will '
                   'remain.\nDo you wish to continue?')
        if not get_user_confirm(message):
            cancel_message = 'Deletion cancelled by user.'
            LOGGER.warning(cancel_message)
            self._logger.warning(cancel_message)
            self._maya_view.message(cancel_message)
            return

        self.show_progress_dialog()

        self._view.progress_dialog.start(asset, asset.size * 4)
        LOGGER.info(f'self.protected_groups: '
                    f'{self._model.delete_protected_groups}')
        asset.delete_all_limbs(memory_locs=self._model.delete_memory_locs,
                protected_groups=self._model.delete_protected_groups)
        self._root_limb_models = []

    @show_error_dialog
    def lock_selected_guides(self, asset: Asset):
        """
        Lock Selected Guides
        """
        self._guides.lock_guides(self.selected_guide_names,
                                 f'{asset.root.guide_locks_grp}')

    @show_error_dialog
    def unlock_selected_guides(self):
        selected_guides = self.selected_guides
        selected_guide_locks = self.selected_guide_locks
        selected_guides.extend(get_guides_from_locks(selected_guide_locks))
        selected_guides = [f'{_}' for _ in set(selected_guides)]
        self._guides.unlock_guides(selected_guides)

    @staticmethod
    def print_guides_matrix_dict(asset: Asset):
        """
        Print guides matrix dict
        """
        # pprint.pprint(asset.get_guides_matrix())
        # pprint.pprint(asset.root.get_guides_matrices(recursive=True))
        pprint.pprint(get_guides_matrices_recursive(asset.root))

    @show_error_dialog
    def select_preset(self) -> AssetStructure:
        """
        ask user for a preset type (asset_structure)
        Returns:

        """
        items = get_asset_structure_names()
        asset_structure_name = get_asset_structure_from_user(items,
                                                             parent=self._view)
        if asset_structure_name is None:
            raise RuntimeError('Unable to get user\'s asset structure choice.')
        return get_asset_structure_from_name(asset_structure_name)

    @undoable
    @show_error_dialog
    @log_time_and_status
    def apply_asset_structure(self, asset, asset_structure: AssetStructure):
        self._logger.info(f'Preset name: {asset_structure.get_name()}')
        self._progress_dialog.start(asset.root.progress, asset_structure.depth)
        asset.apply_preset(asset_structure)

    def set_limbs_mode(self, asset):
        self._asset_controller.set_limbs_mode(asset)

    def set_guides_mode(self, asset):
        self._guides.set_guides_mode(asset)

    def set_animation_mode(self, asset):
        self._rig.set_animation_mode(asset)
    # endregion

    # region Private Methods
    def _actorize(self):
        self.actorize(self.asset)

    def _unactorize(self):
        self.unactorize(self.asset)

    def _delete_asset(self):
        self.delete_asset(self.asset)

    def _build_or_rebuild_asset_guides(self):
        LOGGER.info('build or rebuild asset guides...')
        self.build_or_rebuild_asset_guides(self.asset)

    def _build_or_rebuild_asset_mod(self):
        """
        Create or rebuild asset mod for every limb of the asset.
        """
        self.build_or_rebuild_asset_mod(self.asset)

    def _build_asset_rig(self):
        self.build_asset_rig(self.asset)

    def _rename_asset(self):
        """
        Rename existing asset by setting a new name in the
        'asset_name' attribute of the 'root' LimbLoc instance in the scene.
        """
        self._asset_controller.rename_asset(self.asset)

    @undoable
    def _delete_asset_limbs(self):
        """
        Delete all children limbs of the root
        """
        self.delete_asset_limbs(self.asset)

    @undoable
    def _select_and_apply_preset(self, asset: Asset):
        """
        Apply an asset preset like biped, quadruped insect or arachnid to the
        current asset.
        """
        asset_structure = self.select_preset()

        # ask user confirmation for altering existing asset structure
        children = get_children_limbs(asset.root)
        if children:
            message = ('Root already has attached limbs that may be '
                       'overwritten by new preset.\nDo you want to continue?')
            user_confirm = get_user_confirm(message)
            if user_confirm:
                self.delete_asset_limbs()
            else:
                raise UserCancelledWarning()
        self.apply_asset_structure(asset, asset_structure)

    @undoable
    @log_time_and_status
    def _delete_asset_guides(self, asset):
        """
        Delete asset guides for every limb of the asset. If auto_backup is
        set to True, the asset structure and the guide matrices are first
        automatically exported as new incremented json files.
        """
        if self._model.auto_backup:
            self._asset_controller.export_asset_structure(asset, auto=True)
            self._guides.export_guides_matrix(asset, auto=True)
            self._rig.export_anims_shape(asset, auto=True)
        close_node_editor_windows()
        self._view.progress_dialog.start(asset, asset.size)
        asset.delete_all_guides()

    def _create_sized_asset_guides_and_msh_grp_from_selection(self):
        """
        Run a half actorize:
        - Ask for an asset name and then use it to create a new Pymonk Asset
        - Build Asset Guides
        - Build Asset Mod (msh_grp only)
        - Parent Selected items to the msh_grp

    Use it if you need:
        - to replace the fly guide
        - to adjust the guide controllers size
    (Don't forget to build the final rig when done)
        """
        selected_transforms = self.selected_transforms
        print(selected_transforms)
        height, size = get_height_and_size_from_items(selected_transforms)
        LOGGER.info(f'height: {height}')
        LOGGER.info(f'size: {size}')

        asset = self._asset_controller.get_initialized_asset()

        steps = [(self._guides.build_all_guides, (asset, height, size)),
                 (self._mod.build_all_mod, (asset, selected_transforms))]
        depth = len(steps)
        self._view.progress_dialog.start(asset.root.progress, depth)

        for i, (step, args )in enumerate(steps):
            step(*args)

        return asset

    def _set_limbs_mode(self):
        self._asset_controller.set_limbs_mode(self.asset)

    def _set_guides_mode(self):
        self._guides.set_guides_mode(self.asset)

    def _set_animation_mode(self):
        self._rig.set_animation_mode(self.asset)

    def print_asset_structure(self):
        """
        Print asset structure dict
        """
        pprint.pprint(get_dict(self.asset.root, config=True))
    # endregion
