"""Curve Script Ui Module."""
# Qtpy
from qtpy.QtCore import Signal
from qtpy.QtWidgets import (QVBoxLayout, QWidget, QHBoxLayout, QLineEdit,
                               QGroupBox, QGridLayout)

# Core
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.pymel.core.nodes.selection import get_selected_items
from smks_core.src.qt.widgets.buttons.round_buttons import RoundButton


class CurveScriptWidget(QGroupBox):
    """Curve Script Ui Class."""
    script_selected_curve_clicked = Signal()
    store_curve_script_clicked = Signal()
    create_curve_from_script_clicked = Signal()

    def __init__(self, title='Curve Script', parent=None):
        """Constructor."""
        super().__init__(title, parent=parent)

        self.events = {event: dict()
                       for event in ['New Curve Script Stored', ]}

        intermediate_layout = QVBoxLayout()
        self.setLayout(intermediate_layout)

        self.visibility_widget = QWidget(parent=self)
        intermediate_layout.addWidget(self.visibility_widget)

        curve_script_layout = QVBoxLayout()
        self.visibility_widget.setLayout(curve_script_layout)

        script_selected_curve_btn = RoundButton('list', parent=self)
        script_selected_curve_btn.setToolTip('Script selected curve')
        script_selected_curve_btn.clicked.connect(
                self.script_selected_curve_clicked)

        curve_script_buttons_layout = QHBoxLayout()
        self._curve_scripts_line = QLineEdit('', parent=self)
        self._curve_scripts_line.setToolTip('Curve building script')
        self._curve_scripts_line.setReadOnly(True)

        curve_script_grid_layout = QGridLayout()

        store_curve_script_button = RoundButton(icon='save',
                                                icon_color='yellow')
        store_curve_script_button.setToolTip('Store curve script as '
                                             'ShapePreset')
        store_curve_script_button.clicked.connect(
                self.store_curve_script_clicked)

        create_curve_from_script_button = RoundButton(icon='create')
        create_curve_from_script_button.setToolTip('Create curve from script')
        create_curve_from_script_button.clicked.connect(
                self.create_curve_from_script_clicked)

        curve_script_grid_layout.addWidget(store_curve_script_button, 0, 0)
        curve_script_grid_layout.addWidget(create_curve_from_script_button,
                                           0, 1)

        curve_script_layout.addWidget(script_selected_curve_btn)
        curve_script_layout.addLayout(curve_script_grid_layout)
        curve_script_layout.addWidget(self._curve_scripts_line)

        self.update_curve_scripts_line('')

    @property
    def selected_items(self):
        return get_selected_items()

    # Private callbacks
    def update_curve_scripts_line(self, text: str):
        self._curve_scripts_line.setText(text)

    def _group_box_clicked(self):
        self.visibility_widget.setVisible(self.isChecked())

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
