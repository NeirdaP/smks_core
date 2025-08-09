from smks_core.src.logging.singletons import LOGGER
from qtpy.QtWidgets import QVBoxLayout, QCheckBox

from smks_core.src.projects.BrawlStars.patches import (squash_scale_patch,
                                                       squash_patch, )
from smks_core.src.qt.dialogs.maya_dialog import MayaWidget
from smks_core.src.qt.blocks.item_input_widget import ItemInputWidget
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class SquashWidget(MayaWidget):
    ui_name = 'Squash_Dialog'

    def __init__(self):
        super().__init__()

        self.setLayout(QVBoxLayout())
        self.icon = SmartIcon('squash')
        self.setWindowIcon(self.icon)

        self.meshes_holder = ItemInputWidget(label='Squashable Geometries',
                                             icon='mesh',
                                             transform_type='mesh',
                                             multi=True)

        self.edges_holder = ItemInputWidget(label='Rivet Edges',
                                            icon='rivet',
                                            transform_type='edge',
                                            multi=True)

        self.apply_patch_check_box = QCheckBox('Apply Scale Patch')
        self.apply_patch_check_box.setChecked(True)

        self.layout().addWidget(SmartButton(self._run_patch_only,
                                            icon=SmartIcon('patch')))
        self.layout().addWidget(self.meshes_holder)
        self.layout().addWidget(self.edges_holder)
        self.layout().addWidget(self.apply_patch_check_box)
        self.layout().addWidget(SmartButton(self._add_squash, icon=self.icon))
        self.layout().addStretch(1)

    @property
    def selected_meshes(self):
        return self.meshes_holder.get()

    @property
    def selected_edges(self):
        return self.edges_holder.get()

    def _add_squash(self):
        LOGGER.info('Selected meshes: {}'.format(self.selected_meshes))
        LOGGER.info('Selected edges: {}'.format(self.selected_edges))
        squash_patch(self.selected_meshes, edges=self.selected_edges,
                     apply_patch=self.apply_patch_check_box.isChecked())

    @staticmethod
    def _run_patch_only():
        squash_scale_patch()
