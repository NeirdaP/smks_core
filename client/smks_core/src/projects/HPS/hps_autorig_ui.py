from qtpy.QtCore import Qt
from qtpy.QtWidgets import QVBoxLayout, QLabel

from smks_core.src.projects.HPS.hps_autorig import HpsAutoRig
from smks_core.src.projects.HPS import hps_tools

from smks_core.src.qt import decorators
from smks_core.src.qt.dialogs.maya_dialog import MayaWidget
from smks_core.src.qt.blocks.item_input_widget import ItemInputWidget
from smks_core.src.qt.dialogs.info_dialog import InfoDialog
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class AutorigUi(MayaWidget):
    """Build Rigging Panel."""

    ui_name = 'Hps Autorig'

    def __init__(self):
        """Constructor."""
        super().__init__()

        layout = QVBoxLayout()

        self.setWindowIcon(SmartIcon('automonk', color='yellow'))

        # Update Model --------------------------------------------------------
        # self.models = models
        label = QLabel('Reference locator')
        label.setAlignment(Qt.AlignCenter)
        self.root_holder = ItemInputWidget(label=' ', transform_type='locator',
                                           icon='locator')
        self.root_holder.set('Reference')

        mirror_radius_btn = SmartButton(self._mirror_radius,
                                        icon=SmartIcon('mirror'))
        set_roll_bones_btn = SmartButton(self._place_roll_bones,
                                         icon=SmartIcon('joint'))

        autorig_btn = SmartButton(self._run_autorig,
                                  icon=SmartIcon('automonk',
                                                 color='yellow'))

        for _ in (mirror_radius_btn, set_roll_bones_btn, label,
                  self.root_holder, autorig_btn):
            layout.addWidget(_)
        self.setLayout(layout)

    @property
    def root(self):
        return self.root_holder.get()

    @decorators.show_error_dialog
    def _mirror_radius(self):
        hps_tools.mirror_radius('Right', 'Left', ns='sk:')

    @decorators.show_error_dialog
    def _place_roll_bones(self):
        hps_tools.place_roll_bones(self.root)

    @decorators.show_error_dialog
    def _run_autorig(self):
        autorig = HpsAutoRig(self.root)
        autorig.run()
        info_dialog = InfoDialog('AutoRig performed successfully.')
        info_dialog.exec_()
