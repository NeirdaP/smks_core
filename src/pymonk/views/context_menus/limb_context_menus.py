from qtpy.QtWidgets import QAction

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.qt.widgets.context_menu import ContextMenu


class _AbstractLimbMenu(ContextMenu):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._model = None

    @property
    def model(self):
        return self._model

    def set_model(self, model):
        self._model = model


class LimbEditMenu(_AbstractLimbMenu):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def set_controller(self, controller):
        super().set_controller(controller)
        assert self.model, 'Please set a models using set_model() method first.'

        controller.set_hovered_as_target()
        action_settings = controller.get_limb_edit_action_settings()
        self._add_actions(action_settings)


class LimbAnimateMenu(_AbstractLimbMenu):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def set_controller(self, controller):
        super().set_controller(controller)
        assert self.controller, f'Expected a self.controller, got: ' \
                                f'{self.controller}.'
        assert self.model, 'Please set a models using set_model() method first.'

        assert controller.limb, f'Expected a limb from controller, got: ' \
                                f'{controller.limb}.'

        controller.set_hovered_as_target()

        # Menu title ----------------------------------------------------------
        title = controller.limb.unique_label
        add_ik = controller.limb.add_ik
        ik = controller.limb.ik
        fk = controller.limb.fk
        LOGGER.info(f'limb: {controller.limb}')
        LOGGER.info(f'ik: {ik}')
        LOGGER.info(f'fk: {fk}')

        title_action = QAction(title.capitalize(), self)
        # title_action.setEnabled(False)  # To make it non-selectable
        title_action.triggered.connect(controller.select_limb)
        font = title_action.font()
        font.setBold(True)
        font.setPointSize(14)
        title_action.setFont(font)
        self.addAction(title_action)
        self.addSection('')
        # ---------------------------------------------------------------------

        # Menu content
        action_settings = [(controller.select_all, 'select'), ]
        if add_ik:
            if ik:
                action_settings.append((controller.fk, 'fk'))
            if fk:
                action_settings.append((controller.ik, 'ik'))
        action_settings.append((controller.reset, 'reset'))
        self._add_actions(action_settings)
        # ---------------------------------------------------------------------
