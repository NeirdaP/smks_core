from qtpy.QtWidgets import QProgressBar


YELLOW_STYLE = """
            QProgressBar {
                border: 2px solid grey;
                border-radius: 5px;
                text-align: center;
                color: black;
            }
            QProgressBar::chunk {
                background-color: yellow;
                width: 5px;
            }
        """

GRADIENT_STYLE = """
            QProgressBar::chunk {
                background: QLinearGradient( x1: 0, y1: 0, 
                                             x2: 1, y2: 0,
                                             stop: 0 #78d,
                                             stop: 0.4999 #46a,
                                             stop: 0.5 #45a,
                                             stop: 1 #238 );
                border-bottom-right-radius: 7px;
                border-bottom-left-radius: 7px;
                border: 1px solid black;
            }
        """


class ProgressBar(QProgressBar):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.setStyleSheet(YELLOW_STYLE)


    @property
    def progress(self):
        return self.value()

    @progress.setter
    def progress(self, progress):
        self.setValue(progress)

    def start_progress(self, max_progress):
        self.setMinimum(0)
        self.setMaximum(max_progress)
        self.setValue(0)
        self.setEnabled(True)

    def increment_progress(self) -> int:
        self.progress += 1
        return self.progress

    def update_progress_bar(self, progress, max_progress):
        self.setMinimum(0)
        self.setMaximum(max_progress)
        self.setValue(progress)
        self.setDisabled(progress == self.minimum())

    def end_progress(self):
        self.setMinimum(0)
        self.setMaximum(1)
        self.setValue(1)
