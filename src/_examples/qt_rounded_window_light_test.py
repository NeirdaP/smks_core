import sys
# from PySide import QtCore, QtGui
from qtpy import QtCore, QtGui, QtWidgets


class Custom(QtWidgets.QWidget):
    def __init__(self, *args, **kwargs):
        QtWidgets.QWidget.__init__(self, *args, **kwargs)
        # self.setWindowOpacity(0.9)
        self.setWindowFlags(QtCore.Qt.Popup | QtCore.Qt.FramelessWindowHint)
        self.setWindowTitle('Custom')

        radius = 40.0
        path = QtGui.QPainterPath()
        self.resize(440, 220)
        path.addRoundedRect(QtCore.QRectF(self.rect()), radius, radius)
        mask = QtGui.QRegion(path.toFillPolygon().toPolygon())
        self.setMask(mask)
        self.move(QtGui.QCursor.pos())

        self.setLayout(QtWidgets.QVBoxLayout())
        self.layout().setContentsMargins(radius, radius, 2 * radius, 2 * radius)

        title_bar_layout = QtWidgets.QGridLayout()
        title_bar_layout.setColumnStretch(1, 100)
        self.layout().addLayout(title_bar_layout)
        close_button = QtWidgets.QPushButton('X')
        close_button.clicked.connect(self.close_button_pressed)
        title_bar_layout.addWidget(close_button, 0, 2)
        # self.layout().addWidget(close_button)

        self.layout().addWidget(QtWidgets.QLabel(
            'My Label is a super very long label because I would like to see '
            'how it behaves'))

        ok_button = QtWidgets.QPushButton('Ok')
        ok_button.clicked.connect(self.ok_button_pressed)
        self.layout().addWidget(ok_button)

    def closeEvent(self, event):
        event.accept()
        # sys.exit(app.exec_())

    # def mousePressEvent(self, event):
    #     self.close()

    def ok_button_pressed(self):
        self.accept()

    def close_button_pressed(self):
        self.close()


# if __name__ == "__main__":
#     app = QtGui.QApplication(sys.argv)
#     w = Custom()
#     w.show()
#     sys.exit(app.exec_())

"""
from smks_core._examples import qt_round_windows_light
main = qt_round_windows_light.Custom()
main.show()
"""
