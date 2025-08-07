from qtpy.QtWidgets import QWidget, QHBoxLayout
from qtpy.QtCore import Signal

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.qt.exceptions import MirrorPlaneError
from smks_core.src.qt.widgets.buttons.round_buttons import RoundButton
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton


class MirrorPlaneButtons(QWidget):
    mirror_plane_index_changed = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)

        self._yz = SmartButton(text='YZ')
        self._yz.setCheckable(True)
        self._yz.toggled.connect(self._handle_yz_toggled)

        self._xz = SmartButton(text='XZ')
        self._xz.setCheckable(True)
        self._xz.toggled.connect(self._handle_xz_toggled)

        self._xy = SmartButton(text='XY')
        self._xy.setCheckable(True)
        self._xy.toggled.connect(self._handle_xy_toggled)

        self._buttons = [self._yz, self._xz, self._xy]

        main_layout.addWidget(self._yz)
        main_layout.addWidget(self._xz)
        main_layout.addWidget(self._xy)

        self.setLayout(main_layout)

    @property
    def all_buttons_are_unckecked(self):
        [print(_.isChecked()) for _ in self._buttons]
        return all([not _.isChecked() for _ in self._buttons])


    # region Public Methods
    def set_mirror_plane_index(self, index = int):
        [_.setChecked(False) for _ in self._buttons]
        if index == 0:
            self._yz.setChecked(True)
        elif index == 1:
            self._xz.setChecked(True)
        elif index == 2:
            self._xy.setChecked(True)
    # endregion

    # region Private Methods
    def _block_uncheck_others(self, active_button):
        for btn in self._buttons:
            if btn is not active_button:
                btn.blockSignals(True)
                btn.setChecked(False)
                btn.blockSignals(False)

    def _handle_yz_toggled(self, state: bool):
        self._block_uncheck_others(self._yz)
        if state:
            self.mirror_plane_index_changed.emit(0)
        else:
            self.mirror_plane_index_changed.emit(-1)

    def _handle_xz_toggled(self, state: bool):
        self._block_uncheck_others(self._xz)
        if state:
            self.mirror_plane_index_changed.emit(1)
        else:
            self.mirror_plane_index_changed.emit(-1)

    def _handle_xy_toggled(self, state: bool):
        self._block_uncheck_others(self._xy)
        if state:
            self.mirror_plane_index_changed.emit(2)
        else:
            self.mirror_plane_index_changed.emit(-1)

    # endregion
