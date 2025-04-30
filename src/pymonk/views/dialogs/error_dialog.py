from smks_core.src.qt.dialogs.error_dialog import \
    ErrorDialog as BaseErrorDialog


class ErrorDialog(BaseErrorDialog):
    """Error Dialog."""

    def __init__(self, *args, **kwargs):
        """Constructor."""
        super(ErrorDialog, self).__init__(*args, **kwargs)
