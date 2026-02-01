from PySide2.QtCore import Signal, Qt
from PySide2.QtWidgets import (QVBoxLayout, QGridLayout, QListWidget, QLabel,
                               QHBoxLayout)

from smks_core.api.shaders_tool.view.shader_list_widget_item import ShaderItem
from smks_core.api.shaders_tool.view.shape_list_widget_item import ShapeItem
from smks_core.src.qt.blocks.item_input_widget import ItemInputWidget
from smks_core.src.qt.widgets.maya_widget import MayaWidget
from smks_core.src.qt.widgets.buttons.icon_button import IconWidget
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class ShadersMayaWidget(MayaWidget):
    ui_name = 'Shaders_Dialog'

    geometries_changed = Signal(list)

    delete_ghost_shape_clicked = Signal()
    assign_shader_clicked = Signal()
    restore_shaders_clicked = Signal()
    unassign_shader_clicked = Signal()

    def __init__(self):
        super().__init__()

        self.shader_items = []
        self.shape_items = []
        self.shaders = []

        self.shader_icon = SmartIcon('shader')
        self.warning_icon = SmartIcon('warning')

        self.setWindowIcon(self.shader_icon)
        self.setLayout(QVBoxLayout())

        self.shaded_geometry_holder = ItemInputWidget(label=None,
                                                      button_left=False,
                                                      icon='mesh',
                                                      transform_type='mesh',
                                                      multi=False)
        self.shaded_geometry_holder.items_changed.connect(
                self.geometries_changed)

        list_layout = QGridLayout()

        self.shapes_list_wid = QListWidget()
        self.shapes_list_wid.currentItemChanged.connect(
            self._selected_shape_changed)

        self.shaders_list_wid = QListWidget()
        self.shaders_list_wid.currentItemChanged.connect(
            self._selected_shader_changed)

        for i, label in enumerate(['Shapes', 'Shaders']):
            label_wid = QLabel(label)
            label_wid.setAlignment(Qt.AlignCenter)
            list_layout.addWidget(label_wid, 0, i)
        list_layout.addWidget(self.shapes_list_wid, 1, 0)
        list_layout.addWidget(self.shaders_list_wid, 1, 1)

        diagnosis_layout = QGridLayout()
        diagnosis_icon_layout = QVBoxLayout()
        self.diagnosis_icon = IconWidget()
        diagnosis_icon_layout.addWidget(self.diagnosis_icon)
        diagnosis_icon_layout.addStretch()
        self.diagnosis_label = QLabel()
        self.diagnosis_label.setWordWrap(True)
        diagnosis_layout.addLayout(diagnosis_icon_layout, 0, 0)
        diagnosis_layout.addWidget(self.diagnosis_label, 0, 1)
        diagnosis_layout.setColumnStretch(1, 1)

        self.layout().addWidget(QLabel('Shaded Geometry'))
        self.layout().addWidget(self.shaded_geometry_holder)
        self.layout().addLayout(list_layout)
        self.layout().addLayout(diagnosis_layout)
        buttons_layout = QHBoxLayout()
        for signal in (self.delete_ghost_shape_clicked,
                       self.assign_shader_clicked,
                       self.unassign_shader_clicked,
                       self.restore_shaders_clicked):
            icon_name = signal.__name__[1:]
            button = SmartButton(icon=icon_name, signal=signal)
            buttons_layout.addWidget(button)

        self.layout().addLayout(buttons_layout)
        self.layout().addStretch(1)
        self.setMinimumWidth(600)

    @property
    def selected_shape(self):
        return self.selection_shapes[self.shapes_list_wid.currentRow()]

    @property
    def selected_shader(self):
        return self.shaders[self.shaders_list_wid.currentRow()]

    def clear(self):
        self.shapes_list_wid.clear()
        self.shaders_list_wid.clear()

    def add_shape_item(self, shape_name: str):
        shape_item = ShapeItem(shape_name)
        self.shapes_list_wid.addItem(shape_item)
        return shape_item

    def add_shader_item(self, shader_name: str):
        shader_item = ShaderItem(shader_name)
        self.shaders_list_wid.addItem(shader_item)

    def update_diagnosis(self, message):
        self.diagnosis_icon.setIcon(self.warning_icon)
        self.diagnosis_label.setText(message)

    def _selected_shape_changed(self, shape_item):
        self.shaders_list_wid.clearSelection()
        self._set_shader(None)
        self._set_shape(shape_item)

    def _set_shape(self, shape_item):
        for shader_item in self.shader_items:
            if shape_item:
                shader_item.set_shape(shape_item.shape)
            else:
                shader_item.set_shape(None)

    def _selected_shader_changed(self, shader_item):
        self.shapes_list_wid.clearSelection()
        self._set_shape(None)
        self._set_shader(shader_item)

    def _set_shader(self, shader_item):
        for shape_item in self.shape_items:
            if shader_item:
                shape_item.set_shader(shader_item.shader)
            else:
                shape_item.set_shader(None)
