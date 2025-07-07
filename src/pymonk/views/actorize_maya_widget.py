"""Actorize tool user interface."""
from pathlib import Path
from typing import Union

from qtpy.QtCore import Signal
from qtpy.QtWidgets import (QWidget, QLayout, QVBoxLayout, QGridLayout, QLabel,
                            QCheckBox)

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pymonk.views.dialogs.progress_overview_dialog import (
    ProgressOverviewDialog)
from smks_core.src.qt.dialogs.maya_dialog import MayaWidget
from smks_core.src.qt.widgets.buttons.expanding_button import (
    ExpandingButton)
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class ActorizeMayaWidget(MayaWidget):
    """Pymonk Actorize Dialog."""
    ui_name = 'Pymonk Actorize'
    icon_name = 'pymonk_yellow'

    create_asset_clicked = Signal()
    delete_asset_clicked = Signal()
    rename_asset_clicked = Signal()
    selected_asset_name_changed = Signal(str)

    constraint_msh_grp_changed = Signal(bool)
    create_fly_changed = Signal(bool)
    create_cog_changed = Signal(bool)

    actorize_clicked = Signal()
    create_asset_and_guides_clicked = Signal()
    build_rig_clicked = Signal()
    unactorize_clicked = Signal()

    def __init__(self):
        super().__init__()

        self._progress_dialog = ProgressOverviewDialog('Pymonk Log', self)
        self.setMinimumWidth(200)
        self.setLayout(QGridLayout())

        actorize_button = ExpandingButton(icon='actor',
                                          signal=self.actorize_clicked)
        create_asset_and_guides_btn = SmartButton(
                icon='add_alpha2', signal=self.create_asset_and_guides_clicked)
        build_rig_button = SmartButton(icon='build_alpha2',
                                       signal=self.build_rig_clicked)
        unactorize_button = SmartButton(icon=SmartIcon('delete_alpha2'),
                                        signal=self.unactorize_clicked)

        self._constraint_msh_grp_check_box = QCheckBox(parent=self)
        self._constraint_msh_grp_check_box.stateChanged.connect(
                self.constraint_msh_grp_changed.emit)

        self._create_fly_check_box = QCheckBox(parent=self)
        self._create_fly_check_box.stateChanged.connect(
                self.create_fly_changed.emit)

        self._create_cog_check_box = QCheckBox(parent=self)
        self._create_cog_check_box.stateChanged.connect(
                self.create_cog_changed.emit)


        sequential_buttons_layout = QVBoxLayout()
        for button in (create_asset_and_guides_btn,
                       build_rig_button,
                       unactorize_button):
            sequential_buttons_layout.addWidget(button)
        # ---------------------------------------------------------------------

        settings = [
            (QLabel('Constraint msh_grp'), self._constraint_msh_grp_check_box),
            (QLabel('Create Fly'), self._create_fly_check_box),
            (QLabel('Create Cog'), self._create_cog_check_box),
            (actorize_button, sequential_buttons_layout),
        ]
        for row, q_objects in enumerate(settings):
            for col, q_object in enumerate(q_objects):
                if isinstance(q_object, QWidget):
                    self.layout().addWidget(q_object, row, col)
                elif isinstance(q_object, QLayout):
                    self.layout().addLayout(q_object, row, col)
                else:
                    raise TypeError(f'Expected q_object of type '
                                    f'{QWidget, QLayout}, got: {q_object} of '
                                    f'type: {type(q_object)}.')
        self.setLayout(self.layout())

    @property
    def progress_dialog(self):
        return self._progress_dialog

    def show_progress_dialog(self):
        self._progress_dialog.show()

    def set_create_fly(self, state: bool):
        self._create_fly_check_box.setChecked(state)

    def set_create_cog_state(self, state: bool):
        self._create_cog_check_box.setChecked(state)

    def set_constrain_msh_grp_state(self, state: bool):
        self._constraint_msh_grp_check_box.setChecked(state)

    def set_auto_backup_skin_weights_state(self, state: bool):
        LOGGER.info(f'Setting auto_backup_skin_weights_state: {state}')
        try:
            self._footer.set_auto_backup_skin_weights_state(state)
        except Exception as e:
            LOGGER.warning(str(e))

    def set_directory_path(self, directory_path: Union[str, Path]):
        """Method duplicate because of shared controller initialization."""
        LOGGER.info(f'Setting directory path: {directory_path}')
        try:
            self._footer.set_directory_path(directory_path)
        except Exception as e:
            LOGGER.warning(str(e))
