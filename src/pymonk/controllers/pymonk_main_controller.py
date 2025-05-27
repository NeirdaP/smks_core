from typing import List, Optional

from smks_core.src.exceptions import SelectionError
from smks_core.src.linguistics.english.tools import print_list
from smks_core.src.logging import LOGGER
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.facades.maya_view_facade import MayaViewFacade
from smks_core.src.maya.pymel_scene import get_selected_deformables
from smks_core.src.maya.utils import track_select_order
from smks_core.src.pymonk.api.facades.assets_facade import AssetsFacade
from smks_core.src.pymonk.controllers.view_controllers.pymonk_actorize_view_controller import \
    PymonkActorizeViewController
from smks_core.src.pymonk.core.assets.asset import Asset
from smks_core.src.pymonk.api.controllers._pymonk_asset_controller import (
    _PymonkAssetController)
from smks_core.src.pymonk.core.assets.utils import print_asset_structure
from smks_core.src.pymonk.core.exceptions.limb_models import (
    MissingLimbModelAttributeError)
from smks_core.src.pymonk.core.limbs.settings.utils import (
    get_limb_settings_names, is_custom_build_type, get_limb_settings,
    get_default_limb_settings)
from smks_core.src.pymonk.core.maya.limb_hierarchy_tools import get_dict
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.printing import (
    print_guides_matrix_dict)
from smks_core.src.pymonk.core.maya.limb_part_tools.limb_build_tools import (
    delete_limb_and_children)
from smks_core.src.pymonk.core.maya.limb_part_tools.limb_geometries import (
    add_limb_geometries, remove_limb_geometries)
from smks_core.src.pymonk.core.maya.limb_tools import (
    add_child_limb, set_follower_limbs_from_selection,
    get_or_create_mirror_limb)
from smks_core.src.pymonk.core.maya.limb_type_tools import get_selected_limbs
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.pymonk.core.maya.maya_assets.maya_asset_tools import (
    get_maya_asset_from_root_limb_model)

from smks_core.src.pymonk.core.maya.maya_limb_models.hierarchy import (
    parent_limb_models)
from smks_core.src.pymonk.core.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.src.pymonk.core.maya.maya_limb_models.utils import (
    update_limb_models, get_selected_limb_model_names)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.pymonk.views.blocks.body.graph_views.graph_items.graph_node\
    import GraphNode
from smks_core.src.pymonk.views.rigging_maya_widget import RiggingMayaWidget
from smks_core.src.pymonk.views.signals import LimbAttributeChange
from smks_core.src.python.json_tools import write_json_file
from smks_core.src.python.maths.vectors.data_formats import Vector2

from smks_core.src.python.observer_pattern import connect_signals_to_slots
from smks_core.src.python.time import measure_elapsed_time
from smks_core.src.qt.dialogs.confirm_dialog import ConfirmDialog
from smks_core.src.pymonk.controllers._decorators import (
    update_asset_display)
from smks_core.src.pymonk.controllers.view_controllers.\
    _pymonk_graph_view_controller import _PymonkGraphViewController
from smks_core.src.pymonk.controllers.view_controllers.\
    _pymonk_view_anim_facade import _PymonkViewAnimFacade
from smks_core.src.pymonk.controllers._logging_manager import (
    _PymonkLoggingManager)
from smks_core.src.pymonk.controllers.view_controllers.context_menu_controller\
    import ContextMenuController
from smks_core.src.pymonk.controllers.view_controllers.pymonk_view_controller\
    import PymonkViewController
from smks_core.src.pymonk.models.pymonk_editable_model import (
    PymonkEditableModel)

from smks_core.src.qt.decorators import show_error_dialog


class PymonkMainController:
    """
    Concern: Handling the glue between the Graph View and the Models
    """
    def __init__(self, model: PymonkEditableModel, view: RiggingMayaWidget):
        self._model = model
        self._view = view

        self._logging = _PymonkLoggingManager()
        self._logging.set_dialog(view.progress_dialog)

        self._assets_facade = AssetsFacade()
        self._maya_view = MayaViewFacade()
        track_select_order()
        self._anim_facade = _PymonkViewAnimFacade()

        self._asset_controller = _PymonkAssetController()
        self._view_controller = PymonkActorizeViewController(
                model, view, self._logging.logger)

        self._graph_controller = _PymonkGraphViewController(model.graph, view)
        self._context_menu_controller = ContextMenuController(view)

        # Signals management
        self._signal_to_slot_dict = self._view_controller.signal_to_slot_dict
        self._signal_to_slot_dict.update({
            view.context_menu_requested:
                self._context_menu_controller.get_and_open_context_menu,
            view.create_asset_clicked: self.create_asset_guides_and_msh_grp,

            view.graph_selection_changed:
                self._graph_controller.handle_graph_selection_changed,

            # Signals
            view.item_position_changed: self._set_limb_position,
            view.select_and_apply_preset_clicked: self.select_and_apply_preset,
            view.add_child_limb_on_selected_clicked:
                self.add_child_limb_on_selected,
            view.delete_selected_limbs_clicked: self._delete_selected_limbs,
            view.mirror_asset_limbs_clicked: self._mirror_asset_limbs,
            view.delete_asset_limbs_clicked: self.delete_asset_limbs,

            view.build_or_rebuild_asset_guides_clicked:
                self._build_or_rebuild_asset_guides,
            view.mirror_asset_guides_clicked: self._mirror_asset_guides,
            view.delete_asset_guides_clicked: self._delete_asset_guides,
            view.build_or_rebuild_asset_mod_clicked:
                self._build_or_rebuild_asset_mod,
            view.delete_asset_mod_clicked: self._delete_asset_mod,
            view.build_or_rebuild_asset_rig_clicked:
                self._build_or_rebuild_asset_rig,
            view.delete_asset_rig_clicked: self._delete_asset_rig,

            # LimbSettingsWidget
            view.limbs_attribute_changed: self._set_limbs_attribute,

            # LimbsButtonsWidget
            view.export_preset_clicked:
                self.export_preset_from_asset_structure,
            view.print_asset_structure_clicked: self._print_asset_structure,
            view.update_limb_models_clicked: update_limb_models,
            # view.select_and_apply_preset_clicked: self.change_limb_type,
            view.change_limb_type_clicked: self._select_and_set_new_build_type,
            view.selected_build_type_changed:
                self._handle_selected_build_type_changed,
            view.change_build_type_clicked: self._set_new_build_type,
            view.parent_limbs_clicked: self._parent_selected_limbs,

            # GuidesButtonsWidget
            view.lock_guides_clicked: self._lock_selected_guides,
            view.unlock_guides_clicked: self._unlock_selected_guides,
            view.print_guides_matrix_clicked: self._print_guides_matrix,

            # PymonkFooterWidget
            view.limbs_mode_clicked: self._set_limbs_mode,
            view.guides_mode_clicked: self._set_guides_mode,
            view.anim_mode_clicked: self._set_animation_mode,
            view.refresh_clicked: self._update_current_asset_display,
            view.fit_view_clicked: self._graph_controller.fit_view,
            view.set_background_clicked: self._set_background_path,
            view.select_additional_anims_clicked:
                self._anim_facade.select_additional_anims,

            view.export_asset_structure_clicked: self._export_asset_structure,
            view.import_asset_structure_clicked: self._import_asset_structure,

            view.export_guides_matrix_clicked: self._export_guides_matrix,
            view.import_guides_matrix_clicked: self._import_guides_placement,

            view.export_guide_joints_shape_clicked:
                self._export_guide_joints_shape,
            view.import_guide_joints_shape_clicked:
                self._import_guide_joints_shape,

            view.export_anims_shape_clicked: self._export_anims_shape,
            view.import_anims_shape_clicked: self._import_anims_shape,

            view.mass_import_skin_clicked:
                self._view_controller.import_skin_weight_on_selected,
            view.mass_export_skin_clicked:
                self._view_controller.export_skin_weights_from_selected,

            view.constrain_msh_grp_changed: model.set_constraint_msh_grp,
            view.auto_backup_skin_weights_changed:
                model.set_auto_backup_skin_weights,
        })

    # region Properties
    @property
    def model(self):
        return self._model

    @property
    def view(self):
        return self._view

    @property
    def logger(self):
        return self._logging.logger

    @property
    def asset_controller(self) -> _PymonkAssetController:
        return self._asset_controller

    @property
    def root_limb_models(self):
        return self._assets_facade.root_limb_models

    @property
    def assets(self):
        return self._assets_facade.assets

    @property
    def _asset_structure_data_directory(self):
        return self._model.pipe.asset_structure_data_directory

    @property
    def selected_root_limb_model(self) -> Optional[MayaLimbModel]:
        """
        Returns:
            MayaLimbModel root, based on model's current_root_limb_model_index.
        """
        models = self.root_limb_models
        if not models:
            return None
        return models[self.model.current_root_limb_model_index]

    @property
    def selected_asset(self):
        model = self.selected_root_limb_model
        if not model:
            return None
        # current_asset = MayaAsset(model) if model else None
        asset = get_maya_asset_from_root_limb_model(model)
        if asset:
            return asset
        return None

    @property
    def asset(self):
        return self.selected_asset

    @property
    def selected_limbs(self):
        return get_selected_limbs()

    @property
    def target_limbs(self):
        return self._graph_controller.target_limbs

    @property
    def last_selected_limb(self):
        limb_model = self._graph_controller.get_last_selected_limb_model()
        if not limb_model:
            return None
        limb = self.model.limbs.get(limb_model)
        if limb is None:
            self.asset.initialize_limb_model()
            limb = self.asset_controller.get_initialized_pymel_limb(limb_model)
            self.model.register_limb(limb, limb_model)
            return limb

    @property
    def last_selected_limb_color(self):
        return self.last_selected_limb.color

    @property
    def last_selected_limb_name(self):
        if self.last_selected_limb:
            return self.last_selected_limb.name
        else:
            return None

    @property
    def last_selected_limb_parent(self):
        if self.last_selected_limb:
            return self.last_selected_limb.parent
        else:
            return None

    @property
    def selected_limb(self) -> MayaLimb:
        selected_limbs = self.selected_limbs
        assert len(selected_limbs) == 1, ('Expected exactly 1 selected limb, '
                                          f'got {len(selected_limbs)}.')
        return selected_limbs[0]

    @property
    def mirror_vector(self):
        return self.model.mirror_vector
    # endregion

    # region Public Methods
    def initialize(self):
        # self.view.set_controller(self)
        connect_signals_to_slots(self._signal_to_slot_dict)
        if self.assets:
            self._update_current_asset_display()

        self.view.set_asset_namespaces(self._assets_facade.asset_namespaces)
        self._view_controller.show_view()

    @update_asset_display
    def create_asset(self):
        return self._view_controller.create_asset()

    @update_asset_display
    def create_asset_guides_and_msh_grp(self):
        self._view_controller.create_asset_guides_and_msh_grp()

    @update_asset_display
    def delete_asset(self):
        self._view_controller.delete_asset(self.asset)

    @update_asset_display
    def rename_asset(self):
        """
        Run PymonkViewController.rename_asset() method and then update asset
        display.
        """
        self._view_controller.rename_asset(self.asset)

    @update_asset_display
    def select_and_apply_preset(self):
        """
        Apply an asset preset like biped, quadruped insect or arachnid to the
        current asset.
        """
        self._view_controller.select_and_apply_preset(self.asset)

    @update_asset_display
    def set_follower_limbs(self):
        set_follower_limbs_from_selection(self.selected_limbs)

    @undoable
    @show_error_dialog
    def _select_and_set_new_build_type(self):
        """
        Open the appropriate Dialog to change the selected limbs' build type.
        """
        limbs = self.selected_limbs
        LOGGER.info(f'Changing {len(limbs)} limbs\'s type...')
        for limb in limbs:
            limb_settings = get_default_limb_settings(limb.build_type,
                                                      limb.limb_label)
            LOGGER.info(f'limb_settings: {limb_settings}...')

            new_build_type = self._view.get_new_limb_type_from_user(
                    limb_name=limb.sided_unique_label,
                    limb_color=limb.color,
                    build_type=limb.build_type,
                    conditional_guide_builders=
                    limb_settings.conditional_guide_builders,
                    conditional_post_guide_builders=
                    limb_settings.conditional_post_guide_builders,
                    conditional_mod_builders=
                    limb_settings.conditional_mod_builders,
                    conditional_rig_builders=
                    limb_settings.conditional_rig_builders,
                    conditional_post_rig_builders=
                    limb_settings.conditional_post_rig_builders)
            LOGGER.info(f'build_type: {new_build_type}')

            if not new_build_type or new_build_type == limb.build_type:
                return False
            LOGGER.info('Changing limb_type...')
            limb.build_type = new_build_type

    @undoable
    @show_error_dialog
    @update_asset_display
    def _parent_selected_limbs(self):
        """
        Parent every selected limb to the last limb selected.
        """
        selected_limbs = self.selected_limbs
        # cached_settings = []
        for limb in selected_limbs:
            LOGGER.info(f'{limb}')
            LOGGER.info(f'graph_direction: {limb.graph_direction}')
            # settings = limb.get_user_settings_attributes_dict()
            # cached_settings.append(settings)
            # print_dict(settings, limb.limb_label)

        parent_limb_models(get_selected_limb_model_names())
        # print_list(selected_limbs, 'selected_limbs')
        #
        # new_selection = self.selected_limbs
        # print_list(new_selection, 'new_selection')
        #
        # new_settings = []
        # for limb in selected_limbs:
        #     settings = limb.get_user_settings_attributes_dict()
        #     new_settings.append(settings)
        #
        # print_list(new_settings, 'new_settings')
        #
        #
        # for i, settings_dict in enumerate(cached_settings):
        #     for key, value in settings_dict.items():
        #         LOGGER.info('')
        #         LOGGER.info(f'{i} key: {key}')
        #         cached_value = cached_settings[i][key]
        #         new_value = new_settings[i][key]
        #         LOGGER.info(f'{i} cached value: {value}')
        #         LOGGER.info(f'{i} new value: {value}')
        #         assert cached_value == new_value

    def add_child_limb_on_hovered(self):
        self._add_child_limb_to_limbs(self.asset, self.target_limbs)

    def add_child_limb_on_selected(self):
        """ """
        if not self.selected_limbs:
            raise SelectionError('Expected selected_limbs, got: '
                                 f'{self.selected_limbs}')
        self._add_child_limb_to_limbs(self.asset, self.selected_limbs)

    @undoable
    @show_error_dialog
    @update_asset_display
    def mirror_hovered_limbs(self):
        self._mirror_limbs(self.target_limbs)

    @undoable
    @show_error_dialog
    def mirror_limb_guides(self):
        for target_limb in self.target_limbs:
            target_limb.mirror_guides(from_side=self.model.from_side,
                                      mirror_vector=self.mirror_vector,
                                      custom_shapes=False)
            # self.asset_controller.mirror_limb_guides(target_limb,
            #                                          custom_shapes=False)

    @update_asset_display
    def delete_asset_limbs(self):
        self._view_controller.delete_asset_limbs(self.asset)

    @undoable
    @show_error_dialog
    def add_limb_geometries_on_hovered(self):
        geometries = get_selected_deformables()
        amount = len(geometries)
        for limb in self.target_limbs:
            add_limb_geometries(limb, geometries)
            self._maya_view.message(f'Added {amount} geometries to {limb}.')

    @undoable
    @show_error_dialog
    def remove_limb_geometries_from_hovered(self):
        for limb in self.target_limbs:
            remove_limb_geometries(limb)
            self._maya_view.message(f'Removed all geometries from {limb}.')

    @undoable
    @show_error_dialog
    @update_asset_display
    def delete_hovered_limbs(self):
        """
        Delete all targeted pymel limbs and update graph view display
        """
        for limb in self.target_limbs:
            try:
                delete_limb_and_children(limb)
            except Exception as e:
                LOGGER.warning(str(e))
                pass

    @undoable
    @show_error_dialog
    @update_asset_display
    def _delete_selected_limbs(self):
        """
        Delete all selected limb_models and update graph view display
        """
        selected_limbs = self.selected_limbs
        if not selected_limbs:
            raise SelectionError(f'Expected selected_limbs, got: '
                                 f'{selected_limbs}')
        for limb in selected_limbs:
            try:
                delete_limb_and_children(limb)
            except Exception as e:
                LOGGER.warning(str(e))
                pass

    @undoable
    @show_error_dialog
    @update_asset_display
    def build_asset_rig(self, rebuild=False):
        """
        - Build the rig controllers for every limb of the asset
        - constrain the msh_grp to the fly anim controller (optional).
    (you need to create an asset and build its guides first).
        """
        self._view.show_progress_dialog()
        self._view_controller.build_asset_rig(self.asset, rebuild=rebuild)

    @measure_elapsed_time
    @undoable
    @show_error_dialog
    @update_asset_display
    def _build_or_rebuild_asset_rig(self):
        """
        Create or rebuild asset rig for every limb of the asset.
        """
        self._view_controller.build_or_rebuild_asset_rig(self.asset)

    @update_asset_display
    def _delete_asset_rig(self):
        self._view_controller.delete_asset_rig(self.asset)

    @undoable
    @show_error_dialog
    @update_asset_display
    def delete_hovered_limbs_rig(self):
        """
        Delete all targeted pymel limbs and update graph view display
        """
        target_limbs = self.target_limbs
        for limb in target_limbs:
            limb.delete_rig()

    def export_preset_from_asset_structure(self):
        """Export a new preset from current asset structure."""
        user_file_path = self._view_controller.get_any_file_path_from_user(
                self._asset_structure_data_directory)
        LOGGER.info(f'user_file_path: {user_file_path}')
        write_json_file(get_dict(self.asset.root, config=False),
                        user_file_path)
    # endregion

    # region Private Methods
    def _update_current_asset_display(self):
        """
        Update both the asset label and the graph to display the latest
        state of the asset.
        """
        self._graph_controller.update_asset_display(self.asset)

    @update_asset_display
    def _set_background_path(self):
        """Set a background image file path"""
        self.asset.background_path = (
            self._view_controller.get_existing_file_path_from_user())

    @update_asset_display
    def _build_or_rebuild_asset_guides(self):
        self._view_controller.build_or_rebuild_asset_guides(self.asset)

    @update_asset_display
    def _mirror_asset_guides(self):
        self._view_controller.mirror_asset_guides(self.asset)

    @update_asset_display
    def _delete_asset_guides(self):
        """
        Delete asset guides for every limb of the asset.
        """
        dialog = ConfirmDialog('Do you really want to delete all the guides?')
        if dialog.exec_():
            self._view_controller.delete_asset_guides(self.asset)

    @update_asset_display
    def _build_or_rebuild_asset_mod(self):
        self._view_controller.build_or_rebuild_asset_mod(self.asset)

    def _set_limbs_attribute(self, attribute_change: LimbAttributeChange):
        for limb in self.selected_limbs:
            try:
                limb.attribute.set(attribute_change.attribute,
                                   attribute_change.value)
            except MissingLimbModelAttributeError as e:
                LOGGER.warning(f'{e}. Skipping it.')

    def _delete_asset_mod(self):
        """
        TODO -> Fix msh_grp deletion and lack of skin backup when deleting mod
        on a skinned Rig.
        """
        raise DeprecationWarning('Please use delete asser rig instead.')
        # self._view_controller.delete_asset_mod(self.asset)

    def _mirror_limbs(self, limbs: List[MayaLimb]):
        for limb in limbs:
            # self.asset.mirror(limb, mirror_vector=self.mirror_vector,
            #                   recursive=False)
            get_or_create_mirror_limb(self.asset.root, limb,
                                      mirror_vector=self.mirror_vector)

    def _get_limb_label_from_build_type(self, build_type) -> str:
        """
        Args:
            build_type:

        Returns:
            - given build_type if build_type is not a custom_limb_type
            - user defined limb_label is build_type is a custom_limb_type

        """
        if is_custom_build_type(build_type):
            return self._view.get_limb_label_from_user()  # if custom
        return build_type  # default

    def _get_user_limb_settings(self):
        """
        Asks user for a Limb Type and then returns Limb Settings based on
        user's choice.
        Returns (LimbSettings):
            LimbSettings instance to create a new limb from.
        """
        limb_names = get_limb_settings_names()
        build_type = self._view.get_limb_type_from_user(limb_names)
        LOGGER.info(f'build_type: {build_type}')

        limb_label = self._get_limb_label_from_build_type(build_type)
        LOGGER.info(f'limb_label: {limb_label}')

        return get_limb_settings(build_type, limb_label=limb_label)

    def _set_limb_position(self, graph_node: GraphNode, position: Vector2):
        self._graph_controller.handle_graph_node_position_changed(graph_node,
                                                                  position)

    @undoable
    @show_error_dialog
    @update_asset_display
    def _add_child_limb_to_limbs(self, asset: Asset, limbs: List[MayaLimb]):
        """
        Create a new limb and add it as a child of hovered limb, then update
        graph view asset display.
        Ask user for a limb type, create a new limb of this type and add it as
        a child of hovered limb.
        """
        child_limb_settings = self._get_user_limb_settings()
        LOGGER.info(f'child_limb_settings: {child_limb_settings}')
        self._view.progress_dialog.start(asset, len(limbs))
        for limb in limbs:
            # child_limb = asset.structure.add_child_limb(limb,
            #                                           child_limb_settings)
            root = asset.root
            child_limb = add_child_limb(root_model_name=root.model.name(),
                                        parent=limb,
                                        limb_settings=child_limb_settings)
            LOGGER.info(f'Added new Child limb {child_limb} to {limb}.')
            LOGGER.info(f'child_limb.build_type: {child_limb.build_type}.')
            LOGGER.info(f'child_limb.type: {child_limb.type}.')
            self.logger.info(f'Added new Child limb {child_limb} to {limb}.')

    @update_asset_display
    def _mirror_asset_limbs(self):
        """
        Mirror all sided limbs that should be mirrored
        """
        self._view_controller.mirror_asset_limbs(self.asset)

    def _export_asset_structure(self):
        self._view_controller.export_asset_structure(self.asset)

    @update_asset_display
    def _import_asset_structure(self):
        """
        Import Asset Structure from a json file that will replace current
        limbs' configuration.
        """
        self._view_controller.import_asset_structure(self.asset)

    def _export_guides_matrix(self):
        self._view_controller.export_guides_matrix(self.asset)

    def _import_guides_placement(self):
        self._view_controller.import_guides_placement(self.asset)

    def _export_guide_joints_shape(self):
        self._view_controller.export_guide_joints_shape(self.asset)

    def _import_guide_joints_shape(self):
        self._view_controller.import_guide_joints_shape(self.asset)

    def _export_anims_shape(self):
        self._view_controller.export_anims_shape(self.asset)

    def _import_anims_shape(self):
        self._view_controller.import_anims_shape(self.asset)

    def _lock_selected_guides(self):
        self._view_controller.lock_selected_guides(self.asset)

    def _unlock_selected_guides(self):
        self._view_controller.unlock_selected_guides()

    def _set_limbs_mode(self):
        self._view_controller.set_limbs_mode(self.asset)

    def _set_guides_mode(self):
        self._view_controller.set_guides_mode(self.asset)

    def _set_animation_mode(self):
        self._view_controller.set_animation_mode(self.asset)

    def _print_guides_matrix(self):
        print_guides_matrix_dict(self.asset)

    def _print_asset_structure(self):
        print_asset_structure(self.asset)

    def _handle_selected_build_type_changed(self, build_type):
        self.model.set_selected_build_type(build_type)
        limb_settings = get_default_limb_settings(build_type)

        print_list(limb_settings.conditional_guide_builders,
                   'conditional_guide_builders')
        print_list(limb_settings.conditional_post_guide_builders,
                   'conditional_post_guide_builders')
        print_list(limb_settings.conditional_mod_builders,
                   'conditional_mod_builders')
        print_list(limb_settings.conditional_rig_builders,
                   'conditional_rig_builders')
        print_list(limb_settings.conditional_post_rig_builders,
                   'conditional_post_rig_builders')

        self.view.update_selected_build_type(
                limb_settings.conditional_guide_builders,
                limb_settings.conditional_post_guide_builders,
                limb_settings.conditional_mod_builders,
                limb_settings.conditional_rig_builders,
                limb_settings.conditional_post_rig_builders)

    def _set_new_build_type(self):
        selected_limbs = self.selected_limbs
        LOGGER.info(f'selected_limbs: {selected_limbs}')
        selected_build_type = self.model.selected_build_type
        LOGGER.info(f'selected_build_type: {selected_build_type}')
        for limb in selected_limbs:
            limb.attribute.set(LimbAttribute.BUILD_TYPE, selected_build_type)

    # endregion
