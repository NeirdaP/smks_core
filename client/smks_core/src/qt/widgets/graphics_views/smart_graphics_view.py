from qtpy.QtCore import Qt
from qtpy.QtGui import QPainter
from qtpy.QtWidgets import QGraphicsView, QGraphicsScene, QWidget


class SmartGraphicsView(QGraphicsView):
    """
    A custom QGraphicsView with smart features.

    This class extends the QGraphicsView to provide additional functionality:

    - It automatically sets the `QPainter.Antialiasing` render hint to enable
    antialiasing, resulting in smoother graphics.
    - It sets a new QGraphicsScene upon initialization to enable easy addition
    of QGraphicsItems.
    - It provides a convenient method, `fit_view()`, to automatically adjust the
    view to fit the scene contents with the aspect ratio maintained.
    - It handles the `wheelEvent()` to enable smooth zooming in and out with the
    mouse wheel.

    Usage:
    1. Create an instance of SmartGraphicsView.
    2. Add QGraphicsItems to the scene using `self.scene().addItem(item)`.
    3. Call `fit_view()` to adjust the view to fit the scene contents.
    4. Zoom in and out using the mouse wheel.

    Example:
    ```
    view = SmartGraphicsView()
    view.scene().addItem(item)
    view.fit_view()
    ```

    Methods:
    - fit_view(): Adjusts the view to fit the scene contents while maintaining
    the aspect ratio.
    - wheelEvent(event): Handles the mouse wheel event for smooth zooming.
    """

    def __init__(self, scene: QGraphicsScene=None, parent: QWidget=None):
        super().__init__(parent=parent)
        self.setRenderHint(QPainter.Antialiasing)

    def fit_view(self):
        self.fitInView(
            self.scene().itemsBoundingRect(),
            Qt.AspectRatioMode.KeepAspectRatio)

    def wheelEvent(self, event):
        delta = event.angleDelta().y() / 120
        factor = 1.1 ** delta
        self.scale(factor, factor)
        self._grow_scene_rect_to_viewport()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._grow_scene_rect_to_viewport()

    def _grow_scene_rect_to_viewport(self):
        # Keep sceneRect covering a padded area around the viewport so
        # scrollbars allow panning past itemsBoundingRect() at any zoom.
        # Pad by one viewport in each direction — otherwise, when zoomed
        # in, the viewport rect is smaller than itemsBoundingRect and
        # the union is a no-op.
        viewport_scene_rect = self.mapToScene(
            self.viewport().rect()).boundingRect()
        padded = viewport_scene_rect.adjusted(
            -viewport_scene_rect.width(),
            -viewport_scene_rect.height(),
            viewport_scene_rect.width(),
            viewport_scene_rect.height())
        self.setSceneRect(self.sceneRect().united(padded))
