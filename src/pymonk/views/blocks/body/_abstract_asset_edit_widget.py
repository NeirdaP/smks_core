from qtpy.QtWidgets import QWidget, QGridLayout

from smks_core.src.pymonk.views.blocks.body.tabs.picker.anim_picker_tab_widget import \
    AnimPickerTabWidget


class _AbstractAssetEditWidget(QWidget):
    def __init__(self, scene, parent=None):
        super().__init__(parent=parent)

        self.setEnabled(False)

        self.setLayout(QGridLayout())

        self.layout().setContentsMargins(0, 0, 0, 0)

        # Graph Layout --------------------------------------------------------
        self._anim_picker_tab_widget = AnimPickerTabWidget(scene, parent=self)

    @property
    def current_tab(self):
        return self._anim_picker_tab_widget

    @property
    def refresh(self) -> bool:
        """
        Set to True to force the self.current_graph to re draw itself.
        Returns:
            refresh desired state for the QGraphicsScene.
        """
        return self._refresh

    def set_current_limbs(self, selected_limbs, limbs_dict):
        self.limb_editor.set_current_limbs(selected_limbs, limbs_dict)
        self.selected_limbs_label.set_selected_limbs(selected_limbs)
