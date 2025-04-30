from smks_core.src.qt.dialogs.input_dialogs._abstract import _MayaInputDialog


class InputDialog(_MayaInputDialog):
    """Input Dialog."""

    def __init__(self, option_label=None, parent=None):
        """Constructor."""
        super().__init__()
        if option_label is None:
            option_label = ''
        self.setWindowTitle('Enter Text')
        self.setLabelText('\n'.join([option_label, 'Please enter a name']))
        self.setTextValue('pre filled text')
