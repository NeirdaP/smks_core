"""Skin Tools Module."""
from qtpy.QtWidgets import QWidget, QVBoxLayout, QGroupBox, QTabWidget

from smks_core.src.qt.blocks.copy_skin_weights_buttons_old_widget import \
    MassCopySkinWeightsButtonsWidget
from smks_core.src.qt.blocks.copy_skin_weights_buttons_widget import CopySkinWeightsButtonsWidget
from smks_core.src.qt.blocks.copy_skin_weights_options_widget import CopySkinWeightsOptionsWidget
from smks_core.src.qt.blocks.skin_proxy_copy_widget import SkinProxyCopyWidget
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon
from smks_core.src.python.functions import get_tool_tip_from_function


class CopySkinWeightsWidget(QWidget):
    """Copy Skin Weights"""

    ui_name = 'CopySkinWeightsWidget'
    icon_name = 'copy'


    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)
        self._controller = None

        self.options_widget = CopySkinWeightsOptionsWidget()
        self.buttons_widget = CopySkinWeightsButtonsWidget()
        self.mass_buttons_widget = MassCopySkinWeightsButtonsWidget()
        self.skin_proxy_widget = SkinProxyCopyWidget()

        self.setLayout(QVBoxLayout())

        # Options #############################################################
        options_group_box = QGroupBox('Copy Skin Weights Options')
        options_layout = QVBoxLayout()
        options_group_box.setLayout(options_layout)
        options_layout.addWidget(self.options_widget)


        # Tabs ###############################################################
        tab_widget = QTabWidget()
        for i, widget in enumerate((self.buttons_widget,
                                    self.mass_buttons_widget,
                                    self.skin_proxy_widget)):
            tab_widget.addTab(widget, SmartIcon(widget.icon_name), '')
            tab_widget.setTabToolTip(i, get_tool_tip_from_function(widget))

        self.layout().addWidget(options_group_box, stretch=0)
        self.layout().addWidget(tab_widget, stretch=1)

    @property
    def controller(self):
        return self._controller

    def set_controller(self, controller):
        """
        Set self._controller with given controller and transmit it to any
        attribute that requires it to function.
        Args:
            controller MayaRiggingController: controller instance
        """
        self._controller = controller

        # sub widgets
        self.options_widget.set_controller(controller)
        self.buttons_widget.set_controller(controller)
        self.mass_buttons_widget.set_controller(controller)
        self.skin_proxy_widget.set_controller(controller)

    def update_source_geometry(self, *args, **kwargs):
        self.buttons_widget.update_source_geometry(*args, **kwargs)

    def update_destination_geometry(self, *args, **kwargs):
        self.buttons_widget.update_destination_geometry(*args, **kwargs)
