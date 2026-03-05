"""Scene Ui Module."""
from qtpy.QtWidgets import QVBoxLayout, QHBoxLayout, QSizePolicy

from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.pymel.core.nodes.dag.shapes.utils import (
    delete_items_ghost_shapes)
from smks_core.src.maya.core.nodes.naming.homonyms import get_scene_homonyms
from smks_core.src.maya.core.references_utils import delete_ref_nodes
from smks_core.src.maya.ui.messages import display_hud_message

from smks_core.src.maya.core.nodes.scene_utils import delete_unused_nodes
from smks_core.src.maya.core.plugins import wipe_plugins

from smks_core.src.qt.widgets.maya_widget import MayaWidget
from smks_core.src.qt.dialogs.confirm_dialog import RoundedConfirmDialog
from smks_core.src.qt.widgets.buttons.expanding_button import ExpandingButton


class SceneWidget(MayaWidget):
    """Scene Ui."""

    ui_name = 'scene_dialog'

    def __init__(self):
        """Constructor."""
        super().__init__()

        layout = QVBoxLayout()

        h_layout = QHBoxLayout()

        clean_scene_button = ExpandingButton(icon='clean')
        clean_scene_button.clicked.connect(self._clean_scene)
        clean_scene_button.setText('')
        clean_scene_button.setSizePolicy(QSizePolicy.Expanding,
                                         QSizePolicy.Expanding)
        clean_scene_button.setMinimumWidth(100)

        # Side Buttons --------------------------------------------------------
        buttons_layout = QVBoxLayout()
        self.callbacks = (self._delete_unused_nodes,
                          self._remove_unkown_plugins,
                          self._delete_ghost_shapes,
                          self._delete_ref_nodes
                          )
        icons_dict = {self._delete_unused_nodes: 'unused_node',
                      self._remove_unkown_plugins: 'unknown',
                      self._delete_ghost_shapes: 'ghost_shape',
                      self._delete_ref_nodes: 'reference'}
        for callback in self.callbacks:
            icon_name = icons_dict.get(callback)
            button = ExpandingButton(icon=icon_name)
            button.clicked.connect(callback)
            buttons_layout.addWidget(button)
        # ---------------------------------------------------------------------

        h_layout.addWidget(clean_scene_button)
        h_layout.addLayout(buttons_layout)

        layout.addLayout(h_layout)

        self.setMinimumWidth(400)
        self.setMinimumHeight(200)

        self.setLayout(layout)
        #######################################################################

    # Private methods #########################################################
    @staticmethod
    def _confirm_and_run(message, callbacks):
        parts = message.split(' ')
        action = parts[0]
        targets = ' '.join(parts[1:])
        LOGGER.debug('callbacks:')
        for callback in callbacks:
            LOGGER.debug(f'{SPACE}- {callback}')
        confirm_dialog = RoundedConfirmDialog(f'The Following actions will be '
                                       f'performed:\n\n- {message}\n\nDo you '
                                       f'want to continue?')
        if not confirm_dialog.exec_():
            LOGGER.debug('cleaning cancelled.')
            return False
        for callback in callbacks:
            LOGGER.debug(f'{SPACE}- callback: {callback}')
            amount = callback()
            if amount is not None:
                display_hud_message('{}d {} {}{}'.format(
                    action, amount, targets[:-2], 's' * (amount > 1)))
        return True

    def _get_message(self):
        message = '\n- '.join([c.__doc__ for c in self.callbacks])
        LOGGER.debug('message:')
        LOGGER.debug(message)
        return message

    def _clean_scene(self):
        """Run a complete cleanup of the current scene."""
        self._confirm_and_run(self._get_message(), self.callbacks)

    def _delete_unused_nodes(self):
        """Delete unused nodes."""
        self._confirm_and_run(
            self._delete_unused_nodes.__doc__, [delete_unused_nodes])

    def _remove_unkown_plugins(self):
        """Remove unkown plugins."""
        self._confirm_and_run(
            self._remove_unkown_plugins.__doc__, [wipe_plugins])

    def _delete_ghost_shapes(self):
        """Delete ghost shapes."""
        self._confirm_and_run(
            self._delete_ghost_shapes.__doc__,
            [delete_items_ghost_shapes])

    def _get_scene_homonyms(self):
        """Get scene homonyms."""
        print(get_scene_homonyms())

    def _delete_ref_nodes(self):
        """Delete Reference Nodes."""
        self._confirm_and_run(
            self._delete_ref_nodes.__doc__, [delete_ref_nodes])
