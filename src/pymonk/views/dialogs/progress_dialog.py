from qtpy.QtWidgets import QDialog, QVBoxLayout

from smks_core.src.pymonk.views.blocks.job_widget import JobWidget


class ProgressDialog(QDialog):
    """
    Custom QDialog with a QProgressBar widget and methods to control it such
    as:
    - start_progress
    - increment_progress
    - end_progress
    - update_progress_bar
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setLayout(QVBoxLayout())

        self.progress_widget = JobWidget()
        self.layout().addWidget(self.progress_widget)

    @property
    def status(self):
        return self.progress_widget.status

    @status.setter
    def status(self, new_status: str):
        self.progress_widget.status = new_status

    @property
    def progress_bar(self):
        return self.progress_widget.progress_bar

    @property
    def progress(self):
        return self.progress_widget.progress

    @progress.setter
    def progress(self, progress):
        self.progress_widget.progress = progress

    def start_progress(self, asset, max_progress, status='Initializing...'):
        self.progress_widget.start_progress(asset, max_progress, status)
        self.show()

    def increment_progress(self) -> int:
        return self.progress_widget.increment_progress()

    def end_progress(self, status: str):
        self.progress_widget.end_progress(status)
        self.progress_widget.progress_bar.setValue(0)
        self.accept()

    def update_progress_bar(self, progress, max_progress, status):
        self.progress_widget.update_progress_bar(progress, max_progress,
                                                 status)
