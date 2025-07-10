from pathlib import Path
from typing import List, Dict, Any, Type, Union

from qtpy.QtWidgets import QGridLayout
from qtpy.QtCore import Signal, QPoint, QObject

from smks_core.src.colors.data_formats import Color
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.attributes.custom_attribute import (
    CustomAttribute)

from smks_core.src.pymonk.views.dialogs.change_limb_type_dialog import (
    ChangeLimbTypeDialog)
from smks_core.src.python.maths.vectors.data_formats import Vector2
from smks_core.src.python.observer_pattern import (
    connect_children_signals_to_parent)
from smks_core.src.pymonk.views.blocks.body.pymonk_body_widget import (
    PymonkBodyWidget)
from smks_core.src.pymonk.views.blocks.body.graph_views.graph_items.\
    badge_graph_nodes import BadgeGraphNode
from smks_core.src.pymonk.views.blocks.body.graph_views.graph_items.\
    graph_node import GraphNode
from smks_core.src.pymonk.views.blocks.body.graph_views.graph_items.\
    limb_graph_nodes import LimbNode
from smks_core.src.pymonk.views.blocks.headers.pymonk_header import (
    PymonkHeader)
from smks_core.src.pymonk.views.context_menus.selection_context_menu import (
    SelectContextMenu)

from smks_core.src.pymonk.views.blocks.footers.pymonk_footer_widget import (
    PymonkFooterWidget)
from smks_core.src.pymonk.views.widgets.pymonk_base_main_maya_widget import (
    PymonkBaseMayaWidget)

from smks_core.src.pymonk.views.dialogs.progress_overview_dialog import (
    ProgressOverviewDialog)
from smks_core.src.pymonk.views.utils import (get_edge_color,
                                              get_limb_label_from_user)
from smks_core.src.pymonk.views.signals import LimbAttributeChange
from smks_core.src.qt.utils import place_and_open_context_menu


class RiggingMayaWidget(PymonkBaseMayaWidget):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'PyMonk - Supamonks Python Auto rigging System (beta)'
    icon_name = 'pymonk_yellow'

    # region Signals
    # PymonkHeader
    create_asset_clicked = Signal()
    delete_asset_clicked = Signal()
    rename_asset_clicked = Signal()
    selected_asset_name_changed = Signal(str)

    constraint_msh_grp_changed = Signal(bool)
    create_fly_changed = Signal(bool)
    create_cog_changed = Signal(bool)

    # ActorizeDialog PlaceHolders
    actorize_clicked = Signal()
    create_asset_and_guides_clicked = Signal()
    build_rig_clicked = Signal()
    unactorize_clicked = Signal()

    # ChangeLimbTypeDialog
    selected_build_type_changed = Signal(str)
    change_build_type_clicked = Signal()

    # PymonkBodyWidget
    graph_selection_changed = Signal(list)
    item_position_changed = Signal(QObject, Vector2)
    select_and_apply_preset_clicked = Signal()
    add_child_limb_on_selected_clicked = Signal()
    mirror_asset_limbs_clicked = Signal()
    delete_asset_limbs_clicked = Signal()
    add_limb_geometries_on_selected_clicked = Signal()
    build_or_rebuild_asset_guides_clicked = Signal()
    mirror_asset_guides_clicked = Signal()
    delete_asset_guides_clicked = Signal()
    build_or_rebuild_asset_mod_clicked = Signal()
    delete_asset_mod_clicked = Signal()
    build_or_rebuild_asset_rig_clicked = Signal()
    delete_asset_rig_clicked = Signal()
    lock_guides_clicked = Signal()
    unlock_guides_clicked = Signal()
    print_guides_matrix_clicked = Signal()
    limbs_attribute_changed = Signal(LimbAttributeChange)
    export_preset_clicked = Signal()
    print_asset_structure_clicked = Signal()
    update_limb_models_clicked = Signal()
    change_limb_type_clicked = Signal()
    delete_selected_limbs_clicked = Signal()

    # LimbsGraphicsView
    context_menu_requested = Signal(QPoint)

    # PymonkFooterWidget
    limbs_mode_clicked = Signal()
    guides_mode_clicked = Signal()
    anim_mode_clicked = Signal()
    refresh_clicked = Signal()
    fit_view_clicked = Signal()
    set_background_clicked = Signal()
    select_additional_anims_clicked = Signal()
    show_log_clicked = Signal()
    constrain_msh_grp_changed = Signal(bool)
    auto_backup_skin_weights_changed = Signal(bool)

    print_asset_clicked = Signal()
    export_asset_structure_clicked = Signal()
    import_asset_structure_clicked = Signal()

    export_guides_matrix_clicked = Signal()
    import_guides_matrix_clicked = Signal()

    export_guide_joints_shape_clicked = Signal()
    import_guide_joints_shape_clicked = Signal()

    export_anims_shape_clicked = Signal()
    import_anims_shape_clicked = Signal()

    mass_export_skin_clicked = Signal()
    mass_import_skin_clicked = Signal()
    parent_limbs_clicked = Signal()

    # endregion

    def __init__(self):
        super().__init__()
        self._header = PymonkHeader(parent=self)
        self._body = PymonkBodyWidget(parent=self)
        self._footer = PymonkFooterWidget(parent=self)

        self._progress_dialog = ProgressOverviewDialog('Pymonk Log', self)
        self._change_build_type_dialog = None

        # Propagate signals
        connect_children_signals_to_parent(
                [self._header, self._body, self._footer], self)

        self._header.selected_asset_name_changed.connect(self.setWindowTitle)
        self._footer.show_log_clicked.connect(self.show_progress_dialog)

        # Layout settings
        main_layout = QGridLayout()

        widget_type_stretch = [(self._header, 0),
                               (self._body, 1),
                               (self._footer, 0)]
        for row, (widget, stretch) in enumerate(widget_type_stretch):
            main_layout.addWidget(widget)
            main_layout.setRowStretch(row, stretch)

        self.setLayout(main_layout)


    # region Properties
    @property
    def _scene(self):
        return self._body.scene

    @property
    def hovered_graph_nodes(self) -> List[GraphNode]:
        return self.asset_edit_widget.hovered_graph_nodes

    @property
    def selected_graph_nodes(self) -> List[GraphNode]:
        return self._scene.selectedItems()

    @property
    def graphs(self):
        return self.asset_edit_widget.graphs

    @property
    def current_graph(self):
        return self._body.graph

    @property
    def create_cog(self):
        """Not currently used with Pymonk View"""
        LOGGER.warning('PymonkView has no create_cog widget. Returning False.')
        return False

    @property
    def progress_dialog(self):
        return self._progress_dialog
    # endregion

    # region Public Methods
    def draw_limb(self, parent: LimbNode):
        return self._scene.draw_limb(parent)

    def draw_badge(self, badge_type: Type[BadgeGraphNode],
                  parent: GraphNode=None):
        return self._scene.draw_badge(badge_type, parent=parent)

    def draw_background(self, path: str, pos: Vector2, scale: float):
        return self._scene.draw_background(path, QPoint(pos), scale)

    def draw_line(self, p1: Vector2, p2: Vector2, color: Color):
        return self._scene.draw_line(p1, p2, color)

    def draw_relationship(self, parent: GraphNode, child: GraphNode,
                          followed: bool):
        color, outline_color = get_edge_color(followed)
        return self._scene.draw_relationship(parent, child, color,
                                             outline_color)

    def enable_graph(self):
        self._body.set_enabled(True)

    def clear_graph(self):
        """Clear the QGraphicsScene"""
        self._body.clear_graph()

    def set_asset_namespaces(self, asset_namespace: List[str]):
        """Proxy method"""
        self._header.set_asset_namespaces(asset_namespace)

    def set_graph_minimum_size(self,grid_width: int ,grid_height: int):
        """PRoxy method"""
        LOGGER.info(f'Setting minimum size: {grid_width}, {grid_height}')
        LOGGER.info(f'self._body.graph: {self._body.graph}')
        self._body.graph.setMinimumSize(grid_width, grid_height)

    def update_selection_label(self, limbs, guides, nodes):
        self._body.update_selection_label(limbs, guides, nodes)

    # def update_limb_label(self, limb_models: List[str]):
    #     """proxy method"""
    #     self._body.update_limb_label(limb_models)

    def update_limb_settings_widgets(
            self, common_settings_dict: Dict[CustomAttribute, Any]):
        """Proxy method"""
        self._body.update_limb_settings_widgets(common_settings_dict)

    def get_limb_type_from_user(self, limb_names) -> str:
        """
        Returns:
            User defined limb type name.
        """
        limb_type_menu = SelectContextMenu(limb_names, parent=self)
        limb_type = place_and_open_context_menu(limb_type_menu)
        return limb_type

    def update_selected_build_type(self,
                                   conditional_guide_builders,
                                   conditional_post_guide_builders,
                                   conditional_mod_builders,
                                   conditional_rig_builders,
                                   conditional_post_rig_builders):
        self._change_build_type_dialog.set_builders(
                conditional_guide_builders,
                conditional_post_guide_builders,
                conditional_mod_builders,
                conditional_rig_builders,
                conditional_post_rig_builders)

    def get_new_limb_type_from_user(self,
                                    limb_name,
                                    limb_color,
                                    build_type,
                                    conditional_guide_builders=None,
                                    conditional_post_guide_builders=None,
                                    conditional_mod_builders=None,
                                    conditional_rig_builders=None,
                                    conditional_post_rig_builders=None):
        self._change_build_type_dialog = ChangeLimbTypeDialog(limb_name,
                                                              limb_color,
                                                              build_type,
                                                              parent=self)
        self._change_build_type_dialog.set_builders(
                conditional_guide_builders,
                conditional_post_guide_builders,
                conditional_mod_builders,
                conditional_rig_builders,
                conditional_post_rig_builders)

        self._change_build_type_dialog.build_type_changed.connect(
                self.selected_build_type_changed.emit)

        if self._change_build_type_dialog.exec_():
            self.change_build_type_clicked.emit()

    def get_limb_label_from_user(self, prefilled=None):
        return get_limb_label_from_user(prefilled=prefilled, parent=self)

    def show_progress_dialog(self):
        self._progress_dialog.show()

    def fit_view(self):
        self._body.graph.fit_view()

    def set_directory_path(self, directory_path: Union[str, Path]):
        self._footer.set_directory_path(directory_path)

    def set_constrain_msh_grp_state(self, state: bool):
        self._footer.set_constrain_msh_grp_state(state)

    def set_auto_backup_skin_weights_state(self, state: bool):
        self._footer.set_auto_backup_skin_weights_state(state)

    def set_create_cog_state(self, state: bool):
        """Method duplicate because of shared controller initialization."""
        LOGGER.info(f'Setting create_cog state: {state}')
        try:
            self._create_cog_check_box.setChecked(state)
        except Exception as e:
            LOGGER.warning(str(e))

    def show_asset_buttons(self):
        self._body.show_asset_buttons()

    def show_limbs_buttons(self):
        self._body.show_limbs_buttons()

    def show_guides_buttons(self):
        self._body.show_guides_buttons()
    # endregion
