"""Skin Tools Module."""
from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QVBoxLayout, QGroupBox, QTabWidget, QPushButton

from smks_core.src.python.observer_pattern import (
    connect_children_signals_to_parent)
from smks_core.src.qt.blocks.copy_skin_weights_buttons_old_widget import (
    MassCopySkinWeightsButtonsWidget)
from smks_core.src.qt.blocks.copy_skin_weights_buttons_widget import (
    CopySkinWeightsButtonsWidget)
from smks_core.src.qt.blocks.copy_skin_weights_options_widget.main_widget\
    import CopySkinWeightsOptionsWidget
from smks_core.src.qt.blocks.skin_proxy_copy_widget import SkinProxyCopyWidget
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon
from smks_core.src.python.functions import get_tool_tip_from_function


class CopySkinWeightsWidget(QWidget):
    """Copy Skin Weights"""

    ui_name = 'CopySkinWeightsWidget'
    icon_name = 'copy'

    # CopySkinWeightsOptionsWidget
    surface_association_changed = Signal(str)
    influence_association1_index_changed = Signal(int)
    influence_association2_index_changed = Signal(int)
    influence_association3_index_changed = Signal(int)

    # MassCopySkinWeightsButtonsWidget
    copy_skin_clicked = Signal()
    mirror_skin_clicked = Signal()

    # SkinProxyCopyWidget
    skin_proxy_suffix_changed = Signal(str)

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)
        main_layout = QVBoxLayout()

        self._options_widget = CopySkinWeightsOptionsWidget()

        self._buttons_widget = CopySkinWeightsButtonsWidget()

        self._mass_buttons_widget = MassCopySkinWeightsButtonsWidget()

        self._skin_proxy_widget = SkinProxyCopyWidget()

        connect_children_signals_to_parent([
            self._options_widget, self._buttons_widget,
            self._mass_buttons_widget, self._skin_proxy_widget], self)

        # Options #############################################################
        options_group_box = QGroupBox('Copy Skin Weights Options')
        options_layout = QVBoxLayout()
        options_layout.addWidget(self._options_widget)
        options_group_box.setLayout(options_layout)

        # Tabs ###############################################################
        tab_widget = QTabWidget(parent=self)
        for i, widget in enumerate((self._buttons_widget,
                                    self._mass_buttons_widget,
                                    self._skin_proxy_widget)):
            tab_widget.addTab(widget, SmartIcon(widget.icon_name), '')
            tab_widget.setTabToolTip(i, get_tool_tip_from_function(widget))

        main_layout.addWidget(options_group_box, stretch=0)
        main_layout.addWidget(tab_widget, stretch=1)

        self.setLayout(main_layout)

    def set_controller(self, controller):
        """
        Set self._controller with given controller and transmit it to any
        attribute that requires it to function.
        Args:
            controller MayaRiggingController: controller instance
        """
        raise DeprecationWarning('Please use signals instead')
        # sub widgets
        self._options_widget.set_controller(controller)
        self._buttons_widget.set_controller(controller)
        self._mass_buttons_widget.set_controller(controller)
        self._skin_proxy_widget.set_controller(controller)

    def update_source_geometry(self, *args, **kwargs):
        self._buttons_widget.update_source_geometry(*args, **kwargs)

    def update_destination_geometry(self, *args, **kwargs):
        self._buttons_widget.update_destination_geometry(*args, **kwargs)

    def set_surface_association(self, value):
        self._options_widget.set_surface_association(value)

    def initialize_influence_association_choices(self, influence_associations):
        self._options_widget.initialize_influence_association_choices(
                influence_associations)

    def set_influence_association1_index(self, index: int):
        self._options_widget.set_influence_association1_index(index)

    def set_influence_association2_index(self, index: int):
        self._options_widget.set_influence_association2_index(index)

    def set_influence_association3_index(self, index: int):
        self._options_widget.set_influence_association3_index(index)
