from qtpy.QtWidgets import QVBoxLayout, QTabWidget

from smks_core.src.models.extendable_model import ExtendableModel
from smks_core.src.qt.blocks.rig_fingers_mel_widget import (
    RigFingersMelWidget, RigFingersMelUiModel)
from smks_core.src.qt.widgets.maya_widget import MayaWidget
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class AutomonkMelUiModel(ExtendableModel):
    def __init__(self):
        super().__init__()


class AutomonkMelUi(MayaWidget):
    """
    Automonk Mel
    """
    ui_name = 'Automonk_Mel'

    def __init__(self, model):
        super().__init__()

        self.model = model

        layout = QVBoxLayout()

        tab = QTabWidget()

        settings = (
            (
                RigFingersMelWidget,
                'arm',
                'Limb',
                RigFingersMelUiModel),
        )
        for widget, icon, tab_name, model in settings:
            if model:
                self.controller.extend_model(model())
            tab.addTab(widget(self.model), SmartIcon(icon), tab_name)

        layout.addWidget(tab)
        layout.addStretch()

        self.setLayout(layout)
