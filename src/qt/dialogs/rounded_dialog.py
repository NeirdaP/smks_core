from qtpy.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout
from qtpy.QtGui import QPainter, QPen, QBrush, QColor
from qtpy.QtCore import Qt, QPoint

from smks_core.src.qt.widgets.buttons.default_buttons import (OkButton,
                                                              CancelButton)
from smks_core.src.qt.colors.enums import StyleColor


class RoundedDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.setWindowTitle("Rounded QDialog Example")
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setModal(True)

        # For dragging
        self._dragPos = QPoint()

        # Setup UI
        self.setLayout(QVBoxLayout())

        self._buttons_layout = QHBoxLayout()

        self._accept_button = OkButton(callback=self.accept)
        self._reject_button = CancelButton(callback=self.reject)

        self._buttons_layout.addWidget(self._accept_button)

    @property
    def background_color(self) -> QColor:
        return StyleColor.MAYA_WINDOW

    @property
    def text_color(self) -> QColor:
        return StyleColor.MAYA_WINDOW_TEXT

    @property
    def outline_color(self) -> QColor:
        return StyleColor.MAYA_HIGHLIGHT

    @property
    def outline_width(self) -> int:
        return 8

    # def paintEvent(self, event):
    #     painter = QPainter(self)
    #     painter.setRenderHint(QPainter.Antialiasing)
    #     rect = self.rect()
    #     path = QPainterPath()
    #     radius = 20  # adjust for desired roundness
    #     path.addRoundedRect(rect, radius, radius)
    #     painter.fillPath(path, QBrush(self.background_color))
    #     pen = QPen(self.text_color, 2)
    #     painter.setPen(pen)
    #     painter.drawPath(path)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        rect = self.rect().adjusted(1, 1, -1, -1)  # Adjust to prevent clipping
        radius = 20  # Adjust for desired roundness

        # Fill background
        painter.setBrush(QBrush(self.background_color))
        painter.setPen(Qt.NoPen)  # No outline while filling
        painter.drawRoundedRect(rect, radius, radius)

        # Draw outline separately
        pen = QPen(self.outline_color, self.outline_width)
        painter.setPen(pen)
        painter.drawRoundedRect(rect, radius, radius)

    def mousePressEvent(self, event):
        # Record the position where the mouse was pressed.
        if event.button() == Qt.LeftButton:
            self._dragPos = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        # Move the dialog by the difference between the new and old positions.
        if event.buttons() & Qt.LeftButton:
            self.move(event.globalPos() - self._dragPos)
            event.accept()
