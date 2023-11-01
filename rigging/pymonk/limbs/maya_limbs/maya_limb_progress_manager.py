from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb_properties import \
    MayaLimbProperties


class MayaLimbProgressManager(MayaLimbProperties):
    def __init__(self):
        super().__init__()
        self.handlers = []

        self._progress_status = None
        self._progress = None
        self._max_progress = None

    @property
    def progress_status(self):
        return self._progress_status

    @progress_status.setter
    def progress_status(self, status):
        self.emit_progress(status=status)

    @property
    def progress(self):
        return self._progress

    @progress.setter
    def progress(self, progress):
        self.emit_progress(progress=progress)

    @property
    def max_progress(self):
        return self._max_progress

    @max_progress.setter
    def max_progress(self, max_progress):
        self.emit_progress(max_progress=max_progress)

    def emit_progress(self, progress=None, max_progress=None, status=None):
        self._progress = progress if progress is not None else self.progress
        self._max_progress = (max_progress if max_progress is not None else
                              self.max_progress)
        self._progress_status = status if status else self.progress_status
        for handler in self.handlers:
            handler(self.progress, self.max_progress, self.progress_status)

    def start_progress(self, max_progress):
        self.emit_progress(progress=0, max_progress=max_progress,
                           status='Initializing...')

    def end_progress(self, message):
        self.emit_progress(progress=0, max_progress=0, status=message)
