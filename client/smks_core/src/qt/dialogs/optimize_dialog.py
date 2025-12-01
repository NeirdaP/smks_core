from qtpy.QtWidgets import QVBoxLayout, QHBoxLayout, QPushButton

from smks_core.src.smks_utils.colors import PrefColor
from smks_core.src.smks_utils.logging import LOGGER

from smks_core.src.pymel.core.nodes.selection import get_selected_items
from smks_core.src.maya.core.nodes.dg.deformers.skin_clusters.utils import \
    get_single_influence_items
from smks_core.src.pymel.core.skin_to_constraint import skin_to_constraint
from smks_core.src.qt.dialogs.maya_widget import MayaWidget
from smks_core.src.qt.utils import CustomPalette
from smks_core.src.qt.dialogs.confirm_dialog import RoundedConfirmDialog


class OptimizeWidget(MayaWidget):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Optimize_Dialog'

    def __init__(self):
        # self.model. = model_instance

        # Delete any previous instances that is detected.
        # (Do this before parenting self to main window!)
        self.delete_instances()

        super().__init__()

        # Qt Layout Content
        layout = QVBoxLayout()
        self.setLayout(layout)

        settings_layout = QHBoxLayout()
        layout.addLayout(settings_layout)

        # Clean Scene Button --------------------------------------------------
        replace_skin_by_constraints_button = QPushButton(
                'Replace Skin by Constraints')
        replace_skin_by_constraints_button.setPalette(
                CustomPalette(PrefColor.LIGHT_YELLOW.value).get())
        replace_skin_by_constraints_button.clicked.connect(
            self._replace_skin_by_constraints_button_clicked)
        layout.addWidget(replace_skin_by_constraints_button)
        # ---------------------------------------------------------------------

    # Private methods #########################################################
    # QPushButton.clicked callbacks -------------------------------------------
    def _replace_skin_by_constraints_button_clicked(self):
        selected_items = get_selected_items()
        single_influenced_items = get_single_influence_items(selected_items)

        message = (
            "You are about to remove {} single influence skinCluster nodes and"
            " replace them by parent and scale constraints.\nDo you want to "
            "continue?".format(len(single_influenced_items)))
        my_instance = RoundedConfirmDialog(message)
        if not my_instance.exec_():
            message = "Optimization Aborted by user."
            LOGGER.error(message)
            raise RuntimeError(message)
        skin_to_constraint(single_influenced_items)
