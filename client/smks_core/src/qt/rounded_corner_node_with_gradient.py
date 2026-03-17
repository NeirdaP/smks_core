from qtpy.QtWidgets import QGraphicsView, QGraphicsScene, QGraphicsRectItem
from qtpy.QtGui import QBrush, QPen, QColor, QLinearGradient
from qtpy.QtCore import Qt, QRectF


class TitledRoundedRectItem(QGraphicsRectItem):
    def __init__(self, x, y, w, h, title="Title", radius=15):
        super().__init__(x, y, w, h)
        self.radius = radius
        self.title = title
        self.header_color = QColor(52, 152, 219)  # A nice Blue

    def paint(self, painter, option, widget=None):
        # 1. Setup Painter
        painter.setRenderHint(painter.RenderHint.Antialiasing)
        rect = self.rect()

        # 2. Draw the Main Background/Border
        painter.setPen(self.pen())
        painter.setBrush(self.brush())
        painter.drawRoundedRect(rect, self.radius, self.radius)

        # 3. Create Gradient for the top 1/3
        header_height = rect.height() / 3

        # Gradient starts at top (0) and ends at the 1/3 mark
        gradient = QLinearGradient(0, rect.top(), 0,
                                   rect.top() + header_height)
        gradient.setColorAt(0.0, self.header_color)
        gradient.setColorAt(1.0, Qt.transparent)  # Fade to transparent

        # 4. Clip the painter so the gradient doesn't bleed outside the rounded corners
        painter.save()  # Save state before clipping

        # We create a rounded path for the header area
        from qtpy.QtGui import QPainterPath
        path = QPainterPath()
        path.addRoundedRect(rect, self.radius, self.radius)
        painter.setClipPath(path)

        # Draw the gradient rectangle
        header_rect = QRectF(rect.x(), rect.y(), rect.width(), header_height)
        painter.setPen(Qt.NoPen)
        painter.setBrush(gradient)
        painter.drawRect(header_rect)

        # 5. Draw the Title Text
        painter.setPen(QPen(Qt.white))  # Text color
        font = painter.font()
        font.setBold(True)
        painter.setFont(font)

        # Center the text within the header area
        painter.drawText(header_rect, Qt.AlignCenter, self.title)

        painter.restore()  # Restore state (remove clipping)


def test_view():
    """
    Helper function to test TitledRoundedRectItem's display in a QGraphicsView.
    """
    # Setup Scene and View
    scene = QGraphicsScene()
    view = QGraphicsView(scene)
    view.setRenderHint(view.renderHints().Antialiasing)  # Smooth edges

    # Create the rounded rectangle
    round_rect = TitledRoundedRectItem(0, 0, 200, 100, radius=25)

    # FIX: Set the main body to a dark color so the blue gradient stands out
    round_rect.setBrush(QBrush(QColor("#2c3e50")))
    round_rect.setPen(QPen(Qt.black, 2))

    scene.addItem(round_rect)

    view.setWindowTitle("QtPy Rounded Corners")
    view.resize(400, 300)
    view.show()