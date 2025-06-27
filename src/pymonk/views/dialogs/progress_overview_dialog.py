from collections import namedtuple

from maya import cmds

from qtpy.QtWidgets import (QWidget, QLayout, QDialog, QVBoxLayout,
                            QGridLayout, QTextEdit)
from qtpy.QtGui import QTextCursor, QTextCharFormat

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pymonk.views.widgets.progress_bar import (
    ProgressBar)
from smks_core.src.qt.widgets.buttons.round_buttons import GreenButton
from smks_core.src.qt.colors.enums import LogQColor

from smks_core.src.qt.widgets.buttons.smart_button import SmartButton


class ProgressOverviewDialog(QDialog):
    """
    Custom QDialog with a QProgressBar widget and methods to control it such
    as:
    - start_progress
    - increment_progress
    - end_progress
    - update_progress_bar
    """
    def __init__(self, title: str, view: QDialog):
        super().__init__(parent=view)

        self.setWindowTitle(title)

        main_layout = QGridLayout()

        # Header
        self.header_layout = QVBoxLayout()

        self._clear_button = SmartButton(text='Clear', parent=self)
        self._clear_button.clicked.connect(self.clear_log)

        self.header_layout.addWidget(self._clear_button)

        # Body
        self.text_edit = QTextEdit(parent=self)
        self.text_edit.setReadOnly(True)

        # Footer
        self.footer_layout = QVBoxLayout()

        self._progress_bar = ProgressBar(parent=self)
        self._ok_button = GreenButton(text='Ok', parent=self)
        self._ok_button.clicked.connect(self.handle_ok_button_clicked)
        # self._ok_button.setStyleSheet('QPushButton{background-color: lime; '
        #                              'color: black; font: bold}')

        self.footer_layout.addWidget(self.progress_bar)
        self.footer_layout.addWidget(self._ok_button)

        column = 0
        Setting = namedtuple("Setting", ["q_object", "row", "stretch"])
        layout_settings = [Setting(self.header_layout, 0, False),
                           Setting(self.text_edit, 1, True),
                           Setting(self.footer_layout, 2, False), ]
        for setting in layout_settings:
            q_object = setting.q_object
            if isinstance(q_object, QWidget):
                main_layout.addWidget(q_object, setting.row, column)
            elif isinstance(q_object, QLayout):
                main_layout.addLayout(q_object, setting.row, column)
            main_layout.setRowStretch(setting.row, setting.stretch)

        self.setLayout(main_layout)

    # region Properties
    @property
    def progress_bar(self) -> ProgressBar:
        return self._progress_bar

    @property
    def progress(self):
        return self.progress_bar.progress

    @progress.setter
    def progress(self, progress):
        self.progress_bar.progress = progress
    # endregion

    # region Public Methods
    def append_log(self, message: str, level: str):
        color = LogQColor.from_level(level)
        self.append_colored_text(message, color)

    def clear_log(self):
        """Clear all logged messages."""
        self.text_edit.clear()

    def handle_ok_button_clicked(self):
        """
        Appends an empty line to the log and calls QDialog.accept to close the
        dialog.
        """
        self.append_log('', '')
        return self.accept()

    def append_colored_text(self, message: str, color):
        """
        Append a new line of text to the QLineEdit widget.
        Args:
            message: message to append
            color: text color
        """
        if not self.text_edit:
            return
        cursor = self.text_edit.textCursor()
        cursor.movePosition(QTextCursor.End)

        char_format = QTextCharFormat()
        char_format.setForeground(color)

        cursor.setCharFormat(char_format)
        cursor.insertText(message + '\n')
        self.text_edit.setTextCursor(cursor)
        self.text_edit.ensureCursorVisible()

    def start(self, observer, max_progress: int):
        observer.add_handler(self.increment_progress)
        LOGGER.info(f'Setting max_progress to: {max_progress}')
        self.progress_bar.start_progress(max_progress)

    def increment_progress(self):
        progress = self.progress_bar.increment_progress()
        cmds.refresh()
        return progress

    def end(self):
        self.progress_bar.end_progress()

    def update_progress_bar(self, progress, max_progress, status):
        self.progress_bar.update_progress_bar(progress, max_progress)
        self.job_widget.status = status
    # endregion
