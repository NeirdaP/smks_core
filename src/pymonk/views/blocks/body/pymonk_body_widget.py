from typing import List, Dict, Any

from qtpy.QtCore import Signal, Qt
from qtpy.QtWidgets import (QWidget, QVBoxLayout, QGridLayout, QGraphicsView,
                            QSizePolicy)

from smks_core.src.maya.nodes.attributes.custom_attribute import (
    CustomAttribute)
from smks_core.src.pymonk.views.blocks.body.graph_views.graphics_view import (
    GraphicsView)
from smks_core.src.pymonk.views.blocks.body.selection_label import (
    SelectionLabel)
from smks_core.src.pymonk.views.blocks.body.side_buttons_widget import (
    SideButtonsWidget)

from smks_core.src.python.observer_pattern import (
    connect_child_signals_to_parent_signals)

from smks_core.src.pymonk.views.blocks.limb_settings_widget import (
    LimbSettingsWidget)
from smks_core.src.pymonk.views.signals import LimbAttributeChange
from smks_core.src.pymonk.views.widgets.asset_graphics_scene import (
    AssetGraphicsScene)
from smks_core.src.qt.widgets.buttons.round_buttons import RoundButton
from smks_core.src.qt.widgets.labels.smart_label import SmartLabel


class PymonkBodyWidget(QWidget):
    # SmartGraphicsScene
    graph_selection_changed = Signal(list)

    # AssetStructureButtonsWidget
    select_and_apply_preset_clicked = Signal()
    add_child_limb_on_selected_clicked = Signal()
    mirror_asset_limbs_clicked = Signal()
    delete_asset_limbs_clicked = Signal()
    build_or_rebuild_asset_guides_clicked = Signal()
    mirror_asset_guides_clicked = Signal()
    delete_asset_guides_clicked = Signal()
    build_or_rebuild_asset_mod_clicked = Signal()
    delete_asset_mod_clicked = Signal()
    build_or_rebuild_asset_rig_clicked = Signal()
    delete_asset_rig_clicked = Signal()

    # GuidesButtonsWidget
    lock_guides_clicked = Signal()
    unlock_guides_clicked = Signal()
    print_guides_matrix_clicked = Signal()

    # LimbSettingsWidget
    limbs_attribute_changed = Signal(LimbAttributeChange)

    # LimbsButtonsWidget
    export_preset_clicked = Signal()
    print_asset_structure_clicked = Signal()
    update_limb_models_clicked = Signal()
    change_limb_type_clicked = Signal()
    parent_limbs_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        self._side_buttons_widget = SideButtonsWidget(parent=self)
        connect_child_signals_to_parent_signals(self._side_buttons_widget,
                                                self)

        self._scene = AssetGraphicsScene(parent=self)
        self._scene.selection_changed.connect(self.graph_selection_changed)

        self._graph = GraphicsView(self._scene, parent=self)
        self._graph.setDragMode(QGraphicsView.ScrollHandDrag)

        self._collapse_button = RoundButton(text='>')
        expand_policy = QSizePolicy.Expanding
        size_policy = QSizePolicy(expand_policy, expand_policy)
        self._collapse_button.setSizePolicy(size_policy)
        self._collapse_button.clicked.connect(
                self._handle_collapse_button_clicked)

        self._limb_settings_widget = LimbSettingsWidget(parent=self)
        self._limb_settings_widget.limbs_attribute_changed.connect(
                self.limbs_attribute_changed)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)

        layout = QGridLayout()

        self._selection_label = SelectionLabel()

        self._limb_label = SmartLabel(parent=self)
        self._limb_label.setAlignment(Qt.AlignCenter)

        for col, (label, widget, stretch) in enumerate([
            (None, self._side_buttons_widget, False),
            (None, self._graph, True),
            (None, self._collapse_button, False),
            (None, self._limb_settings_widget, False)]):

            if label:
                layout.addWidget(label, 0, col)
            layout.addWidget(widget, 1, col)
            layout.setColumnStretch(col, stretch)

        main_layout.addWidget(self._selection_label)
        main_layout.addLayout(layout)
        # self.layout().addWidget(limbs_button_widget)

        self.setLayout(main_layout)

        self.update_selection_label([], [], [])  # init

    @property
    def scene(self):
        return self._scene

    @property
    def graph(self):
        return self._graph

    # region Public Methods
    def set_enabled(self, state: bool=True):
        self.setEnabled(state)
        self._graph.setEnabled(state)

    def clear_graph(self):
        """Clear the QGraphicsScene"""
        self._scene.clear()

    def update_selection_label(self, limbs: List[str], guides: List[str],
                               nodes: List[str]):
        self._selection_label.set_selection(limbs, guides, nodes)

    # def update_limb_label(self, limb_models):
    #     amount = len(limb_models)
    #
    #     message = get_message_from_limb_models(limb_models)
    #
    #     self._limb_label.set_marked(amount > 1)  # mark when superior to 1
    #     self._limb_label.setText(message)

    def update_limb_settings_widgets(
            self, common_settings_dict: Dict[CustomAttribute, Any]):
        self._limb_settings_widget.set_widgets_value_from_dict(
                common_settings_dict)

    def show_asset_buttons(self):
        self._side_buttons_widget.show_asset_buttons()

    def show_limbs_buttons(self):
        self._side_buttons_widget.show_limbs_buttons()

    def show_guides_buttons(self):
        self._side_buttons_widget.show_guides_buttons()
    # endregion

    # region Private Methods
    def _handle_collapse_button_clicked(self):
        initial_state = self._limb_settings_widget.isVisible()
        brackets = '<>'
        state = 1 - initial_state
        self._collapse_button.setText(brackets[state])
        self._limb_settings_widget.setVisible(state)
    # endregion
