from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QCheckBox

from smks_core.src.pymonk.views.widgets._mirror_direction_radio_button_layout\
    import _MirrorDirectionRadioButtonLayout
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class AbstractFooterWidget(QWidget):
    refresh_clicked = Signal()
    fit_view_clicked = Signal()
    set_background_clicked = Signal()
    select_additional_anims_clicked = Signal()
    show_log_clicked = Signal()
    constrain_msh_grp_changed = Signal(bool)
    auto_backup_skin_weights_changed = Signal(bool)

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        refresh_icon = SmartIcon('refresh')
        fit_icon = SmartIcon('fit_view', color='yellow')
        image_icon = SmartIcon('character_image', color='yellow')
        select_icon = SmartIcon('select')
        show_log_icon = SmartIcon('chat', color='yellow')

        patch_icon = SmartIcon('patch', color='yellow')

        self._constrain_msh_grp_check_box = QCheckBox('Constrain msh grp',
                                                      parent=self)
        self._constrain_msh_grp_check_box.setToolTip('Constrain msh_grp')
        self._constrain_msh_grp_check_box.stateChanged.connect(
                self.constrain_msh_grp_changed.emit)

        self._auto_backup_skin_weights_check_box = QCheckBox(
                'Auto backup skin weights', parent=self)
        self._auto_backup_skin_weights_check_box.setToolTip('Auto backup skin '
                                                           'weights before '
                                                           'deleting rig.')
        self._auto_backup_skin_weights_check_box.stateChanged.connect(
                self.auto_backup_skin_weights_changed.emit)

        self._refresh_btn = SmartButton(icon=refresh_icon, parent=self,
                                        signal=self.refresh_clicked)
        self._fit_view_btn = SmartButton(icon=fit_icon, parent=self,
                                         signal=self.fit_view_clicked)
        self._set_background_btn = SmartButton(
                icon=image_icon, parent=self,
                signal=self.set_background_clicked)
        self._select_additional_anims_btn = SmartButton(
                icon=select_icon, signal=self.select_additional_anims_clicked,
                parent=self)
        self._show_log_btn = SmartButton(
                icon=show_log_icon, signal=self.show_log_clicked, parent=self)

        self._mirror_direction_radio_button_layout = (
            _MirrorDirectionRadioButtonLayout())

    # def set_controller(self, ctrl):
    #     raise DeprecationWarning('Please stop using set_controller method '
    #                              'and use signals instead.')
    #     subscribes = {
    #         self.refresh_btn: ctrl._update_current_asset_display,
    #         self.fit_view_btn: ctrl.fit_view,
    #         self.set_background_btn: ctrl.set_background_path,
    #         self.select_additional_anims_btn: ctrl.select_additional_anims,
    #         self.show_log_btn: ctrl.show_progress_dialog,
    #     }
    #     for smart_button, callback in subscribes.items():
    #         smart_button.subscribe(callback)
    #
    #     self._constraint_msh_grp_check_box.stateChanged.connect(
    #             ctrl.set_constraint_msh_grp_state)
    #     self._constraint_msh_grp_check_box.setChecked(False)
    #
    #     self.mirror_direction_radio_button_layout.set_controller(ctrl)
