from smks_core.src.qt.dialogs.input_dialogs.name_input_dialog import (
    NameInputDialog)


class RiggingNameInputDialog(NameInputDialog):
    def __init__(self, prefilled_name, label_text='Please enter a base name',
                 option_label=None, parent=None):
        super().__init__(text_value=prefilled_name, label_text=label_text,
                         option_label=option_label, parent=parent)
