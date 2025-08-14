from qtpy.QtCore import Signal
from qtpy.QtWidgets import QDialog, QVBoxLayout

from smks_core.src.pipe.config import TaskType
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton


class TaskTypeSelectionDialog(QDialog):
    mod_clicked = Signal()
    rig_clicked = Signal()
    facial_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        main_layout = QVBoxLayout()

        # settings = ((TaskType.MOD, self.mod_clicked),
        #             (TaskType.RIG, self.rig_clicked),
        #             (TaskType.FACIAL, self.facial_clicked))

        for i, task_type in enumerate(TaskType):
            button = SmartButton(text=task_type.value)
            button.clicked.connect(lambda checked_state=False,
                                          x=i: self.done(x))
            main_layout.addWidget(button)

        self.setLayout(main_layout)
        