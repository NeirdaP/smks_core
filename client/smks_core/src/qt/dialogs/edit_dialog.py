from qtpy.QtCore import Qt
from qtpy.QtGui import QPixmap
from qtpy.QtWidgets import (QDialog, QVBoxLayout, QGridLayout, QLabel,
                               QHBoxLayout, QPushButton)

from smks_core.src.qt.colors.enums import StyleColor
from smks_core.src.qt.styles.utils import get_style
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon
from smks_core.src.resources import get_icon_path_from_name
from smks_core.src.smks_utils.colors import CssColor


class EditDialog(QDialog):
    """Edit Dialog."""

    def __init__(self, parameters, *args, **kwargs):
        """Constructor."""
        super().__init__(*args, **kwargs)

        self.setWindowTitle('Edit Reference Dialog')
        self.setWindowIcon(SmartIcon('edit'))
        self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)
        self.setModal(True)

        red = CssColor.RED.value
        green = CssColor.GREEN.value
        yellow = CssColor.YELLOW.value

        self.setStyleSheet(get_style(font='bold'))

        layout = QVBoxLayout()

        # Label ---------------------------------------------------------------

        title_layout = QGridLayout()
        title_layout.setColumnStretch(1, 100)

        center_layout = QVBoxLayout()

        warning_label1 = QLabel()
        warning_label2 = QLabel()
        icon_path = get_icon_path_from_name('warning')
        warning_pixmap = QPixmap(icon_path)
        warning_label1.setPixmap(warning_pixmap)
        warning_label1.setAlignment(Qt.AlignLeft)

        warning_label2.setPixmap(warning_pixmap)
        warning_label2.setAlignment(Qt.AlignRight)

        main_label = QLabel('You are about to edit a reference node')
        main_label.setAlignment(Qt.AlignCenter)
        main_label.setStyleSheet(f'QLabel {{color: {yellow}}}')

        tooltip_layout = QGridLayout()
        settings = (('The following', None),
                    ('Current Values', red),
                    ('Will be changed into', None),
                    ('New Values', green))

        tooltip_layout.setColumnStretch(0, 50)
        tooltip_layout.setColumnStretch(5, 50)
        for i, (text, color) in enumerate(settings):
            column = i + 1
            label = QLabel(text)
            label.setStyleSheet(f'QLabel {{color: {color}}}')
            tooltip_layout.addWidget(label, 0, column)
        center_layout.addWidget(main_label)
        center_layout.addLayout(tooltip_layout)

        title_layout.addWidget(warning_label1, 0, 0)
        title_layout.addLayout(center_layout, 0, 1)
        title_layout.addWidget(warning_label2, 0, 2)

        layout.addLayout(title_layout)

        h_box_layout = QHBoxLayout()
        grid_layout = QGridLayout()
        grid_layout.setColumnStretch(1, 50)
        grid_layout.setColumnStretch(5, 50)
        for i, (label, (curr, new)) in enumerate(parameters):
            row = i
            title_lbl = QLabel(f'{label}:')
            old_lbl = QLabel(curr)
            old_lbl.setStyleSheet(f'QLabel {{color: {red}}}')
            if new != curr:
                new_lbl = QLabel(f'{new}')
                new_lbl.setStyleSheet(f'QLabel {{color: {green}}}')
            else:
                new_lbl = QLabel(new)
            grid_layout.addWidget(title_lbl, row, 0)
            if label != 'File Path':
                grid_layout.addWidget(old_lbl, row, 2)
                grid_layout.addWidget(QLabel('>>'), row, 3)
                grid_layout.addWidget(new_lbl, row, 4)

        h_box_layout.addLayout(grid_layout)
        # h_box_layout.addStretch()
        layout.addLayout(h_box_layout)
        layout.addWidget(old_lbl)
        layout.addWidget(new_lbl)
        # ----------------------------------------------------------------------

        # Buttons -------------------------------------------------------------
        buttons_layout = QHBoxLayout()
        settings = (('Ok', green, self.accept),
                    ('Cancel', red, self.reject))
        for label, color, callback in settings:
            button = QPushButton(label)
            button.clicked.connect(callback)
            button.setStyleSheet(get_style(bg_color=color,
                                           text_color=StyleColor.DARK_GREY,
                                           font='bold'))
            buttons_layout.addWidget(button)
        layout.addLayout(buttons_layout)
        # ----------------------------------------------------------------------

        self.setLayout(layout)
