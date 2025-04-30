from qtpy.QtWidgets import QWidget, QGridLayout, QLabel, QApplication, QStyle
from qtpy.QtCore import Qt, QTimer


class MessageWidget(QWidget):
    def __init__(self, message, parent=None):
        super().__init__(parent)

        # Set the widget attributes
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)

        self.outline = QLabel(message)
        self.outline.setStyleSheet('QLabel {color: black; font-weight: 900;}')

        # Create a label for the message
        self.label = QLabel(message)
        self.label.setStyleSheet('QLabel {color: yellow; font-weight: 700;}')

        self.label.setAlignment(Qt.AlignCenter)

        # Add the label to the layout
        self.setLayout(QGridLayout())
        self.layout().addWidget(self.outline, 0, 0)
        self.layout().addWidget(self.label, 0, 0)

        # Set a timer to hide the widget after a certain time (e.g., 5 seconds)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.hide)
        self.timer.start(5000)  # 5000 milliseconds (5 seconds)

    def center_message(self):
        # Center the widget on the primary screen

        print(f'Centering message {self.label.text()}...')
        screen = QApplication.primaryScreen()
        screen_geometry = screen.geometry()
        widget_rect = self.geometry()
        self.move((screen_geometry.width() - widget_rect.width()) // 2,
                  (screen_geometry.height() - widget_rect.height()) // 2)


def example_test():
    # Usage example
    custom_widget = MessageWidget("Je suis ton pere")
