from smks_core.src.qt.dialogs.input_dialogs._abstract import _MayaInputDialog


class NamePatternInputDialog(_MayaInputDialog):
    """Input Dialog."""

    def __init__(self, optional_label='', pre_filled=''):
        """Constructor."""
        super().__init__()
        self.setWindowTitle('Enter Name Pattern')

        text_label_value = 'Please enter a name pattern'
        if optional_label:
            text_label_value = '\n'.join([optional_label, text_label_value])
        self.setLabelText(text_label_value)

        pre_filled_value = pre_filled if pre_filled else 'pre filled text'
        self.setTextValue(pre_filled_value)
