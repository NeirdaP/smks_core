from pathlib import Path

from smks_core.src.qt.dialogs.input_dialogs.input_dialog import InputDialog


class FilePathInputDialog(InputDialog):
    """Name Input Dialog."""

    def __init__(self, name=None, *args, **kwargs):
        """Constructor."""
        super().__init__(*args, **kwargs)
        self.setLabelText('Please enter a file path')
        if name:
            self.setTextValue(name)
        else:
            self.setTextValue('file_path')

    @property
    def path(self) -> Path:
        return Path(self.textValue())
