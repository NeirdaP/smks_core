from smks_core.src.pymonk.views.blocks.body._abstract_asset_edit_widget import \
    _AbstractAssetEditWidget


class PycoeurBodyWidget(_AbstractAssetEditWidget):
    def __init__(self, scene, parent=None):
        super().__init__(scene, parent=parent)

        # Tabs ----------------------------------------------------------------
        self.layout().addWidget(self._anim_picker_tab_widget, 0, 0)
