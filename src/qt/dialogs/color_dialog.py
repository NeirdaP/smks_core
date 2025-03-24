from qtpy.QtGui import QColor
from qtpy.QtWidgets import QPushButton, QDialog, QGridLayout

import smks_core.src.maya.colors.utils
import smks_core.src.maya.nodes.shapes.colors.utils
from smks_core.src.logging import LOGGER
from smks_core.src.maya.constants import MAYA_COLORS
from smks_core.src.python.properties import ctrl_property


class ColorButton(QPushButton):
    def __init__(self, dialog, color_name, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._controller = None
        self.color_name = color_name
        self.dialog = dialog
        LOGGER.debug('self.parent(): {}'.format(self.parent()))
        self.clicked.connect(self._set_item_color)

    selected_items = ctrl_property('selected_items')

    @property
    def controller(self):
        return self._controller

    def set_controller(self, controller):
        self._controller = controller

    def _set_item_color(self):
        """Set Item Color."""
        smks_core.src.maya.nodes.shapes.colors.utils.set_color(self.color_name)
        self.dialog.accept()


class ColorDialog(QDialog):
    """Color Picking Dialog."""

    def __init__(self, *args, **kwargs):
        """."""
        super().__init__(*args, **kwargs)

        self.setWindowTitle('Pick a Color')

        max_row = 3
        colors = list(MAYA_COLORS)
        max_col = len(colors) / max_row

        self.setLayout(QGridLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)
        self.layout().setSpacing(0)
        self.item_dict = {}
        self.buttons = []
        for i, (color_name, rgb_code) in enumerate(colors):

            button = ColorButton(self, color_name)
            self.buttons.append(button)

            self.buttons[i].setContentsMargins(0, 0, 0, 0)
            col = i / 3
            row = i % 3
            self.layout().addWidget(self.buttons[i], row, col)

            # Set Button Color
            q_color = QColor(rgb_code[0] * 255,
                             rgb_code[1] * 255,
                             rgb_code[2] * 255)
            self.buttons[i].setStyleSheet('QPushButton {background-color: %s;}'
                                          % (q_color.name()))
            self.item_dict[color_name] = button

    def set_controller(self, controller):
        [btn.set_controller(controller) for btn in self.buttons]


# class ColorPicker(QtWidgets.QWidget):
#     def __init__(
#             self, dialog=None, colors=list(MAYA_COLORS),
#             max_row=3, parent=None):
#         super(ColorPicker, self).__init__(parent=parent)
