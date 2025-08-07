from qtpy.QtCore import Qt, QSize
from qtpy.QtGui import QPixmap
from qtpy.QtWidgets import (QDialog, QVBoxLayout, QGraphicsView,
                            QGraphicsScene, QPushButton, QApplication)

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.qt.styles.utils import get_style


class ThumbnailDialog(QDialog):
    """Thumbnail Dialog."""

    def __init__(self, parent):
        """Constructor."""
        super().__init__()
        self.parent = parent
        offsetSize = self.parent.size()

        self._decoration_height = None
        self.winframe_w = 4
        self.winframe_h = 8

        self.setWindowTitle('Get Thumbnail')
        self.setWindowFlags(Qt.CustomizeWindowHint)
        self.setWindowFlags(Qt.WindowCloseButtonHint)
        self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)
        default_size = QSize(100, 100)
        self.resize(default_size)
        self.setModal(True)

        self.move(self.parent.pos().x() + offsetSize.width() + 20,
                  self.parent.pos().y() / 1.5)

        self.thumbnail_layout = QVBoxLayout()
        self.thumbnail_layout.setContentsMargins(0, 0, 0, 0)
        self.thumbnail_layout.setSpacing(0)
        self.setLayout(self.thumbnail_layout)

        self.thumbnail_layout.addWidget(self.create_graphics_view())
        self.thumbnail_layout.addWidget(self.create_save_button())

    def create_graphics_view(self):
        """Create and return a new QGraphicsView."""
        self.graphics_view = QGraphicsView(self)
        self.graphics_view.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.graphics_view.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.graphics_view.setResizeAnchor(self.graphics_view.NoAnchor)
        self.graphics_view.setTransformationAnchor(self.graphics_view.NoAnchor)
        self.graphics_view.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        self.graphics_view.setCursor(Qt.SizeAllCursor)

        self.caputred_desktop = self.capture_desktop()
        self.graphics_scene = QGraphicsScene()
        self.pixmap = self.graphics_scene.addPixmap(self.caputred_desktop)
        self.graphics_view.setScene(self.graphics_scene)

        return self.graphics_view

    def create_save_button(self):
        debug = 0
        self.save_button = QPushButton('Save')
        self.save_button.setStyleSheet(get_style(bg_color='green',
                                                 text_color='dark grey',
                                                 font='bold'))
        if debug:
            self.save_button.clicked.connect(self.save_button_clicked)
        else:
            self.save_button.clicked.connect(self.accept)
        return self.save_button

    def capture_desktop(self):
        desktop = QApplication.desktop()
        self.desktop_pixmap = QPixmap.grabWindow(desktop.winId(),
                                                 0, 0,
                                                 desktop.width(),
                                                 desktop.height())
        return self.desktop_pixmap

    def resizeEvent(self, QResizeEvent):
        """Subclassed resizeEvent."""
        current_width = self.width()
        current_height = self.height()

        ideal_width = current_width
        ideal_height = current_height

        if current_width > current_height:
            ideal_width = current_height
        elif current_height > current_width:
            ideal_height = current_width

        self.graphics_view.resize(ideal_width, ideal_height)

    def save_button_clicked(self):
        """Save."""
        LOGGER.info("save_button_clicked...")
        LOGGER.info(f"Graphics Size: {self.graphics_view.frameSize()}")

    def get_thumbnail(self):
        """Return Thumbnail pixmap."""
        thumbnail_pixmap = QPixmap.grabWidget(self.graphics_view)
        return thumbnail_pixmap

    def moveEvent(self, event):
        """Redefined QWidget.moveEven()."""
        pos = event.pos()
        x = pos.x()
        y = pos.y()
        if self._decoration_height is None:
            style = self.style()
            self._decoration_height = style.pixelMetric(
                    style.PM_TitleBarHeight)
            self.winframe_w = 3
        self.pixmap.setPos(-x - self.winframe_w,
                           -y - self._decoration_height - self.winframe_h)
