from qtpy.QtWidgets import QWidget

from smks_core.src.qt.dialogs.input_dialogs.input_dialog import InputDialog


class NameInputDialog(InputDialog):
    """Name Input Dialog."""

    def __init__(self,
                 title: str = 'Name input',
                 label_text: str = 'Please enter a base name',
                 text_value: str= 'new_item',
                 option_label: str=None,
                 parent: QWidget=None):
        """

        Args:
            title: optional dialog title. Defaults to 'Enter Name'.
            label_text: optional tooltip label. Defaults to 'Enter Name'.
            text_value:
            option_label:
            parent:
        """
        super().__init__(option_label=option_label, parent=parent)
        self.setWindowTitle(title)
        self.setLabelText(label_text)
        self.setTextValue(text_value)
