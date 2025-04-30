from qtpy.QtWidgets import QSlider
from qtpy.QtGui import QPainter
from qtpy.QtCore import Qt


class LodSlider(QSlider):
    def __init__(self, *args, **kwargs):
        super(LodSlider, self).__init__(*args, **kwargs)
        self.setOrientation(Qt.Horizontal)
        self.setRange(0, 2)
        self.setTickPosition(QSlider.TicksBelow)
        self.setTickInterval(1)
        self.setMaximumWidth(50)
        width = self.width()
        self.value_range = self.maximum() - self.minimum()
        manipulator_width = 3
        self.first_step = (manipulator_width // 2) + 3
        tick_width = width - (manipulator_width * 2)
        self.step = tick_width // self.value_range

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setPen(Qt.darkGray)
        height = self.height()
        for i in range(0, self.value_range + 1, self.tickInterval()):
            x = self.first_step + (self.step * i)
            tick_y_min = height // 2
            tick_y_max = height // 2.5
            position = x, tick_y_min
            painter.drawLine(*position, x, tick_y_max)
            position = x - 4, height
            painter.drawText(*position, str(i + 1))
