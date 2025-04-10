from typing import List, Dict, Any

from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QVBoxLayout, QGridLayout, QGraphicsView

from smks_core.src.maya.nodes.attributes.custom_attribute import \
    CustomAttribute
from smks_core.src.python.observer_pattern import \
    connect_child_signals_to_parent_signals
from smks_core.src.pymonk.views.blocks.body.tabs.graph_views.graphics_view import \
    GraphicsView
from smks_core.src.pymonk.views.blocks.body.tabs.limbs.asset_structure_buttons_widget import \
    AssetStructureButtonsWidget
from smks_core.src.pymonk.views.blocks.body.tabs.limbs.limbs_buttons_widget import \
    LimbsButtonsWidget

from smks_core.src.pymonk.views.blocks.limb_settings_widget import LimbSettingsWidget
from smks_core.src.pymonk.views.utils import LimbAttributeChange
from smks_core.src.pymonk.views.widgets.asset_graphics_scene import \
    AssetGraphicsScene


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

    # LimbSettingsWidget
    limbs_attribute_changed = Signal(LimbAttributeChange)

    # LimbsButtonsWidget
    export_preset_clicked = Signal()
    print_asset_structure_clicked = Signal()
    update_limb_models_clicked = Signal()
    change_limb_type_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        structure_buttons = AssetStructureButtonsWidget(parent=self)
        connect_child_signals_to_parent_signals(structure_buttons, self)

        self._scene = AssetGraphicsScene(parent=self)
        self._scene.selection_changed.connect(self.graph_selection_changed)

        self._graph = GraphicsView(self._scene, parent=self)
        self._graph.setDragMode(QGraphicsView.ScrollHandDrag)

        self._limb_settings_widget = LimbSettingsWidget(parent=self)
        self._limb_settings_widget.limbs_attribute_changed.connect(
                self.limbs_attribute_changed)

        limbs_button_widget = LimbsButtonsWidget(parent=self)
        limbs_button_widget.export_preset_clicked.connect(
                self.export_preset_clicked)
        limbs_button_widget.print_asset_structure_clicked.connect(
                self.print_asset_structure_clicked)
        limbs_button_widget.update_limb_models_clicked.connect(
                self.update_limb_models_clicked)
        limbs_button_widget.change_limb_type_clicked.connect(
                self.change_limb_type_clicked)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(main_layout)

        layout = QGridLayout()
        for col, (widget, stretch) in enumerate(
                [(structure_buttons, False),
                 (self._graph, True),
                 (self._limb_settings_widget, False)]):
            layout.addWidget(widget, 0, col)
            layout.setColumnStretch(col, stretch)

        self.layout().addLayout(layout)
        self.layout().addWidget(limbs_button_widget)

    @property
    def scene(self):
        return self._scene

    @property
    def graph(self):
        return self._graph

    def set_enabled(self, state: bool=True):
        self.setEnabled(state)
        self._graph.setEnabled(state)

    def clear_graph(self):
        """Clear the QGraphicsScene"""
        self._scene.clear()

    def update_limb_label(self, limb_models: List[str]):
        """proxy method"""
        self._limb_settings_widget.set_limb_label_from_limb_models(limb_models)

    def update_limb_settings_widgets(
            self, common_settings_dict: Dict[CustomAttribute, Any]):
        self._limb_settings_widget.set_widgets_value_from_dict(
                common_settings_dict)
