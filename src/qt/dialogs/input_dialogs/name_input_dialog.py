from smks_core.src.qt.dialogs.input_dialogs.input_dialog import InputDialog


class NameInputDialog(InputDialog):
    """Name Input Dialog."""

    def __init__(self, name='new_item', label_text='Please enter a base name',
                 option_label=None, parent=None):
        """Constructor."""
        super().__init__(option_label=option_label, parent=parent)
        self.setWindowTitle('Enter Name')
        self.setLabelText(label_text)
        self.setTextValue(name)
