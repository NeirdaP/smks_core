from qtpy.QtCore import Qt
from qtpy.QtWidgets import QGraphicsView, QGraphicsScene

from smks_core.src.qt.widgets.graphics_views.sorted_graphics_view import (
    SortedGraphicsView)


class MayaLikeGraphicsView(SortedGraphicsView):
    def __init__(self, scene, parent=None):
        super().__init__(scene, parent=parent)

        self.setDragMode(QGraphicsView.NoDrag)
        self.alt_middle_pressed = False
        self._last_mouse_pos = None  # Store the last mouse position

        # Scene
        self.scene().setItemIndexMethod(QGraphicsScene.NoIndex)

        self.setCacheMode(QGraphicsView.CacheBackground)

        self.setTransformationAnchor(QGraphicsView.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.AnchorViewCenter)

        self.scale(0.8, 0.8)

        # self._draw_icon()

    def mousePressEvent(self, event):
        if (event.button() == Qt.MiddleButton
                and event.modifiers() & Qt.AltModifier):
            self.alt_middle_pressed = True
            # self.last_mouse_pos = self.mapToScene(event.pos())
            self._last_mouse_pos = event.pos()
        else:
            super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        if (event.button() == Qt.MiddleButton
                and event.modifiers() & Qt.AltModifier):
            self.alt_middle_pressed = False
            self._last_mouse_pos = None
        else:
            super().mouseReleaseEvent(event)

    def mouseMoveEvent(self, event):
        """
        Reimplemented mouse move event handler with custom panning behavior.

        If the Alt key and middle mouse button are pressed, the view will
        pan smoothly based on the mouse movement.

        Parameters:
        - event (QMouseEvent): The mouse move event object.

        Note:
        - Press and hold the Alt key while dragging the middle mouse button
        to enable panning.
        - If the Alt key and middle mouse button are not pressed, the
        default behavior of the parent class (QGraphicsView) will be
        executed.

        Example:
        ```
        def mouseMoveEvent(self, event):
            # Your additional custom behavior here, if needed.

            # Call the base class implementation to handle other mouse move
            events.
            super().mouseMoveEvent(event)
        ```
        """
        if self.alt_middle_pressed:
            current_scene_pos = self.mapToScene(event.pos())
            last_scene_pos = self.mapToScene(self._last_mouse_pos)
            delta_scene = current_scene_pos - last_scene_pos
            self.horizontalScrollBar().setValue(
                self.horizontalScrollBar().value() - delta_scene.x())
            self.verticalScrollBar().setValue(
                self.verticalScrollBar().value() - delta_scene.y())
            self._last_mouse_pos = event.pos()
        else:
            super().mouseMoveEvent(event)

    def keyPressEvent(self, event):
        """
        Reimplemented key press event handler with custom navigation and
        scaling.

        This method handles key press events to enable custom navigation and
        scaling functionality for the QGraphicsView.

        Supported Navigation:
        - Arrow keys: Move the view 10 pixels in the corresponding direction
        (Up, Down, Left, Right).
        - Key F: Fit the view to show all scene contents, maintaining aspect
        ratio.

        Supported Scaling:
        - Key Plus (+): Scale up the view by a factor of 1.2.
        - Key Minus (-): Scale down the view by a factor of 1 / 1.2.

        Parameters:
        - event (QKeyEvent): The key press event object.

        Note:
        - For navigation, use the arrow keys or the letter F (for fit view).
        - For scaling, use the Plus (+) and Minus (-) keys.
        - If the pressed key does not match any of the supported actions, the
        base class implementation will be called.

        Example:
        ```
        def keyPressEvent(self, event):
            # Your additional custom behavior here, if needed.

            # Call the base class implementation to handle other key press
            events.
            super().keyPressEvent(event)
        ```
        """
        key = event.key()
        if key == Qt.Key_Up:
            self.verticalScrollBar().setValue(
                self.verticalScrollBar().value() - 10)
        elif key == Qt.Key_Down:
            self.verticalScrollBar().setValue(
                self.verticalScrollBar().value() + 10)
        elif key == Qt.Key_Left:
            self.horizontalScrollBar().setValue(
                self.horizontalScrollBar().value() - 10)
        elif key == Qt.Key_Right:
            self.horizontalScrollBar().setValue(
                self.horizontalScrollBar().value() + 10)
        elif key == Qt.Key_Plus:
            self._scale_view(1.2)
        elif key == Qt.Key_Minus:
            self._scale_view(1 / 1.2)
        elif key == Qt.Key_F:
            self.fit_view()
        else:
            QGraphicsView.keyPressEvent(self, event)
