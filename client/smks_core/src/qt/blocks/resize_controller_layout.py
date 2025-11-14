from qtpy.QtCore import Qt
from qtpy.QtGui import QColor, QPalette
from qtpy.QtWidgets import (QVBoxLayout, QPushButton, QSlider, QHBoxLayout,
                            QLabel)

from smks_core.src.pymel.core.nodes.selection import (get_selected_items,
                                                      select_items)
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.pymel.core.nodes.dag.shapes.utils import scale_shapes


class ResizeControllerLayout(QVBoxLayout):
    @staticmethod
    def _update_button_style(button, checked, color):
        color_style = ''
        if checked:
            color_style = 'color: {}'.format(color)
        button.setStyleSheet('QPushButton { %s }' % color_style)

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.blue_color = QColor(255, 200, 0)
        self.yellow_color = QColor(0, 200, 255)

        self.default_value = 100

        self.x_button = None
        self.y_button = None
        self.z_button = None

        label = QLabel('Resize on:')

        resize_layout = QHBoxLayout()

        axes_layout = QHBoxLayout()

        axes_layout.addWidget(label)

        axes_layout.addStretch()
        callbacks = (
            self.x_pressed,
            self.y_pressed,
            self.z_pressed
        )
        buttons = []
        for callback in callbacks:
            axis = callback.__name__.split('_')[0].capitalize()
            button = QPushButton(axis)
            button.setCheckable(True)
            axes_layout.addWidget(button)
            buttons.append(button)
        axes_layout.addStretch()
        self.x_button, self.y_button, self.z_button = buttons
        for button, callback in zip(buttons, callbacks):
            button.toggled.connect(callback)
            button.setChecked(True)

        min_button = QPushButton('-')
        min_button.setMaximumWidth(20)
        min_button.clicked.connect(self.min_button_clicked)
        plus_button = QPushButton('+')
        plus_button.clicked.connect(self.plus_button_clicked)
        plus_button.setMaximumWidth(20)

        min_button.setStyleSheet('QPushButton { color: lightBlue }')
        plus_button.setStyleSheet('QPushButton { color: yellow }')

        self.size_slider = QSlider(Qt.Horizontal)
        self.size_slider.setRange(0, self.default_value * 2)
        self.size_slider.setValue(self.default_value)
        self.size_slider.setTickInterval(50)
        self.size_slider.setTickPosition(QSlider.TicksBelow)
        self.size_slider.valueChanged.connect(self._size_slider_value_changed)
        self.size_slider.sliderReleased.connect(self._size_slider_released)
        self.size_slider.setToolTip("Drag right to increase and left to "
                                    "decrease selected controler's size")

        resize_layout.addWidget(min_button)
        resize_layout.addWidget(self.size_slider)
        resize_layout.addWidget(plus_button)

        self.addLayout(axes_layout)
        self.addLayout(resize_layout)

    def scale_selected_items(self, scale_value):
        selected_items = get_selected_items()
        buttons = (self.x_button, self.y_button, self.z_button)

        scale_values = (scale_value, scale_value, scale_value)
        LOGGER.info('scale_values (old): {}'.format(scale_values))

        scale_values = [
            (1 - b.isChecked()) + scale_value * b.isChecked() for b in buttons]
        LOGGER.info('scale_values (new): {}'.format(scale_values))

        for item in selected_items:
            scale_shapes(item, scale=scale_values)
        select_items(selected_items)

    def _size_slider_value_changed(self):
        value = float(self.size_slider.value()) / self.default_value
        LOGGER.debug('value: {}'.format(value))
        if value > 1:
            color = self.blue_color
            color.setAlpha((value - 1) * 255)
        else:
            color = self.yellow_color
            color.setAlpha((1 - value) * 255)
        palette = QPalette(color, Qt.darkGray)
        LOGGER.debug('color: {}'.format(color.toRgb()))

        self.size_slider.setPalette(palette)

    def _size_slider_released(self):
        value = float(self.size_slider.value())
        LOGGER.debug('value: {}'.format(value))
        scale_value = value / self.default_value
        self.scale_selected_items(scale_value)

        self.size_slider.setValue(self.default_value)

    def min_button_clicked(self):
        self.scale_selected_items(.99)

    def plus_button_clicked(self):
        self.scale_selected_items(1.01)

    def x_pressed(self, checked):
        LOGGER.debug('checked: {}'.format(checked))
        self._update_button_style(self.x_button, checked, 'red')

    def y_pressed(self, checked):
        LOGGER.debug('checked: {}'.format(checked))
        self._update_button_style(self.y_button, checked, 'lime')

    def z_pressed(self, checked):
        LOGGER.debug('checked: {}'.format(checked))
        self._update_button_style(self.z_button, checked, 'blue')
