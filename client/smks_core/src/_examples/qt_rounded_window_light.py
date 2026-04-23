from qtpy.QtCore import Qt, QRectF
from qtpy.QtWidgets import QWidget
from qtpy.QtGui import QPainterPath, QRegion, QCursor


class CustomRoundWidget(QWidget):
    def __init__(self, *args, **kwargs):
        QWidget.__init__(self, *args, **kwargs)
        # self.setWindowOpacity(0.9)
        self.setWindowFlags(Qt.Popup | Qt.FramelessWindowHint)
        self.setWindowTitle('Custom')

        radius = 40.0
        path = QPainterPath()
        self.resize(440, 220)
        path.addRoundedRect(QRectF(self.rect()), radius, radius)
        mask = QRegion(path.toFillPolygon().toPolygon())
        self.setMask(mask)
        self.move(QCursor.pos())

    def closeEvent(self, event):
        event.accept()
        # sys.exit(app.exec_())

    # def mousePressEvent(self, event):
    #     self.close()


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
