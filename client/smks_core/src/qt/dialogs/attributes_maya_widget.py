# Qtpy
from qtpy.QtCore import Signal
from qtpy.QtWidgets import QVBoxLayout, QTabWidget

# Smks_Core
from smks_core.src.models.extendable_model import ExtendableModel
from smks_core.src.python.observer_pattern import (
    connect_children_signals_to_parent)
from smks_core.src.qt.blocks.attributes_variations_widget import (
    AttributesVariationsWidget)
from smks_core.src.qt.blocks.report_attributes_widget import (
    ReportAttributesWidget)
from smks_core.src.qt.dialogs.maya_widget import MayaWidget
from smks_core.src.qt.dialogs.reset_attributes_widget import (
    ResetAttributesWidget)
from smks_core.src.qt.signals import ItemChange
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class AttributesDialogModel(ExtendableModel):
    """Attributes Dialog Model."""
    def __init__(self):
        super().__init__()


class AttributesMayaWidget(MayaWidget):
    """Attributes Dialog."""
    ui_name = 'Attributes Dialog'

    add_separator_attribute_clicked = Signal()

    # ReportAttributesWidget
    non_linear_deform_handle_changed = Signal(ItemChange)
    non_linear_attribute_holder_proxy_changed = Signal(ItemChange)
    report_deformer_attributes_clicked = Signal()
    report_blendshape_attributes_clicked = Signal()

    # AttributesVariationsWidget
    source_item_changed = Signal(ItemChange)
    dest_item_changed = Signal(ItemChange)

    # ResetAttributesWidget
    translate_attributes_changed = Signal(bool)
    rotate_attributes_changed = Signal(bool)
    scale_attributes_changed = Signal(bool)
    user_defined_attributes_changed = Signal(bool)
    reset_attr_clicked = Signal()

    def __init__(self):
        """Constructor."""
        super().__init__()

        main_layout = QVBoxLayout()

        self._report_attributes_widget = ReportAttributesWidget(parent=self)
        self._attributes_variation_widget = AttributesVariationsWidget(
                parent=self)
        self._reset_attributes_widget = ResetAttributesWidget(parent=self)

        connect_children_signals_to_parent([
            self._report_attributes_widget,
            self._attributes_variation_widget,
            self._reset_attributes_widget], self)

        settings = ([self._report_attributes_widget, 'Report Attributes'],
                    [self._attributes_variation_widget,
                     'Attributes Variations'],
                    [self._reset_attributes_widget, 'Reset Attributes'])

        tab_widget = QTabWidget(parent=self)
        tab_widget.addTab(self._report_attributes_widget, 'Report Attributes')
        tab_widget.addTab(self._attributes_variation_widget,
                          'Attributes Variations')
        tab_widget.addTab(self._reset_attributes_widget, 'Reset Attributes')

        self._add_separator_btn = SmartButton(icon=SmartIcon('separator',
                                                            color='yellow'))
        self._add_separator_btn.clicked.connect(
                self.add_separator_attribute_clicked.emit)

        main_layout.addWidget(tab_widget)
        main_layout.addWidget(self._add_separator_btn)
        main_layout.addStretch()
        self.setLayout(main_layout)

    def set_use_explicit_long_names_state(self, state: bool):
        self._report_attributes_widget.set_use_explicit_long_names_state(state)
