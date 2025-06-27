from enum import Enum

from qtpy.QtWidgets import (QWidget, QGridLayout, QPushButton, QLabel,
                            QSizePolicy, QVBoxLayout)
from qtpy.QtCore import Qt

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.qt.colors.enums import NiceQColor
from smks_core.src.qt.styles.utils import get_style


class Sections(Enum):
    CONDITIONS = 'Condition'
    BUILDERS = 'Builders'


class LimbBuildersWidget(QWidget):
    @staticmethod
    def _get_color_from_condition(condition):
        LOGGER.info(f'Getting color from condition: {condition}')
        if condition is True:
            color = NiceQColor.GREEN
        elif isinstance(condition, str):
            color = NiceQColor.YELLOW
        else:
            color = NiceQColor.ORANGE
        LOGGER.info(f'color: {color}')
        style = get_style(text_color=color)
        return style

    @staticmethod
    def _get_text_from_condition(condition):
        if isinstance(condition, str):
            # condition_text = f'{self.limb_name}.{condition}'
            condition_text = condition
        else:
            condition_text = ''
        return condition_text

    @classmethod
    def clear_layout(cls, layout: QGridLayout):
        while layout.count():
            # Take the item at index 0
            item = layout.takeAt(0)

            # Check if the item has a widget
            widget = item.widget()
            if widget is not None:
                # If it's a widget, delete it
                widget.deleteLater()
            else:
                # If it's a layout, clear it recursively
                sub_layout = item.layout()
                if sub_layout is not None:
                    cls.clear_layout(sub_layout)

            # Finally, delete the item itself
            del item

    def __init__(self, limb_name, parent=None):
        super().__init__(parent=parent)

        self.limb_name = limb_name
        self._builders = None

        main_layout = QVBoxLayout()
        self.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Expanding)

        self.grid_layout = QGridLayout()

        main_layout.addLayout(self.grid_layout)
        main_layout.addStretch(1)
        self.setLayout(main_layout)

    def _add_condition_labels(self):
        sections = [_.value for _ in Sections]
        for col in range(2):
            label = sections[col]
            # Column stretch
            self.grid_layout.setColumnStretch(col, 0)

            # Label
            q_label = QLabel(label)
            q_label.setAlignment(Qt.AlignCenter)

            q_label.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Fixed)
            layout = QVBoxLayout()
            layout.addWidget(q_label)
            layout.setStretch(0, 1)
            self.grid_layout.addLayout(layout, 0, col)

    def get_builders(self):
        return [self.item(i).text() for i in range(self.count())]

    def set_builders(self, builders: list):
        self.clear_layout(self.grid_layout)
        self._add_condition_labels()
        for row, (condition, builder) in enumerate(builders):
            style = self._get_color_from_condition(condition)
            LOGGER.info(f'style: {style}')
            condition_text = self._get_text_from_condition(condition)

            for col, string in enumerate([condition_text, builder]):
                button = QPushButton(string)
                button.setStyleSheet(style)
                self.grid_layout.addWidget(button, row + 1, col)
