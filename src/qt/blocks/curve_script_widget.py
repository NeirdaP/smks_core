"""Curve Script Ui Module."""
from qtpy.QtWidgets import (QVBoxLayout, QWidget, QHBoxLayout, QLineEdit,
                               QGroupBox, QGridLayout)

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.pymel_scene._selection import get_selected_items

from smks_core.src.pymonk.core.exceptions.views import NoControllerError

from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class CurveScriptWidget(QGroupBox):
    """Curve Script Ui Class."""

    def __init__(self, title='Curve Script', parent=None):
        """Constructor."""
        super().__init__(title, parent=parent)

        self._controller = None

        self.events = {event: dict()
                       for event in ['New Curve Script Stored', ]}

        intermediate_layout = QVBoxLayout()
        self.setLayout(intermediate_layout)

        self.visibility_widget = QWidget()
        intermediate_layout.addWidget(self.visibility_widget)

        curve_script_layout = QVBoxLayout()
        self.visibility_widget.setLayout(curve_script_layout)

        self.script_selected_curve_btn = SmartButton(icon=SmartIcon('list'))
        curve_script_layout.addWidget(self.script_selected_curve_btn)
        # ---------------------------------------------------------------------

        # ---------------------------------------------------------------------
        curve_script_buttons_layout = QHBoxLayout()
        self.curve_scripts_line = QLineEdit()
        self.curve_scripts_line.setReadOnly(True)
        self.curve_scripts_line.textChanged.connect(
            self._curve_script_line_text_changed)
        curve_script_layout.addWidget(self.curve_scripts_line)

        # ---------------------------------------------------------------------
        curve_script_grid_layout = QGridLayout()
        curve_script_layout.addLayout(curve_script_grid_layout)

        # ---------------------------------------------------------------------
        self.store_curve_script_button = SmartButton()
        curve_script_grid_layout.addWidget(self.store_curve_script_button, 0, 0)
        # ---------------------------------------------------------------------

        # ---------------------------------------------------------------------
        self.create_curve_from_script_button = SmartButton()
        curve_script_grid_layout.addWidget(
                self.create_curve_from_script_button, 0, 1)
        # ---------------------------------------------------------------------

    @property
    def controller(self):
        if self._controller is None:
            raise NoControllerError('Please set a controller first.')
        return self._controller

    @property
    def model(self):
        return self.controller.model

    @property
    def curve_script(self):
        return self.controller.curve_script

    @property
    def selected_items(self):
        return get_selected_items()

    def _script_selected_curve(self):
        self.controller.script_selected_curve()
        self._update_curve_scripts_line()

    def set_controller(self, controller):
        self._controller = controller
        self.script_selected_curve_btn.subscribe(self._script_selected_curve)
        self.store_curve_script_button.subscribe(
            self.controller.store_curve_script)
        self.create_curve_from_script_button.subscribe(
            self.controller.create_curve_from_script)
        self._initialize()

    # Private callbacks
    def _update_curve_scripts_line(self):
        self.curve_scripts_line.setText(str(self.curve_script))

    def _group_box_clicked(self):
        self.visibility_widget.setVisible(self.isChecked())

    def _initialize(self):
        self._update_curve_scripts_line()
        # self.setChecked(False)
        # self._group_box_clicked()

    @staticmethod
    def _curve_script_line_text_changed(text):
        LOGGER.debug(f'text: {text}')
        return

    def get_subscribers(self, event):
        return self.events[event]

    def register(self, event, who, callback=None):
        LOGGER.debug(f'registering object {who} as a subscriber for event '
                     f'{event} with callback {callback}')
        if callback is None:
            callback = getattr(who, 'update')
        self.get_subscribers(event)[who] = callback

    def unregister(self, event, who):
        del self.get_subscribers(event)[who]

    def dispatch(self, event, message):
        for subscriber, callback in list(self.get_subscribers(event).items()):
            LOGGER.debug(f'event: {event}')
            LOGGER.debug(f'subscriber: {subscriber}')
            LOGGER.debug(f'callback: {callback}')
            callback()
