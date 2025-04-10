from qtpy.QtWidgets import QVBoxLayout

from smks_core.src.pymonk.views.blocks.body.picker.anim_picker_buttons_widget\
    import AnimPickerButtonsWidget
from smks_core.src.pymonk.views.blocks.body.picker.picker_graphics_view\
    import PickerGraphicsView


class AnimPickerTabWidget:
    tab_label = 'Picker'

    def __init__(self, scene, parent=None):
        super().__init__(parent=parent)

        main_layout = QVBoxLayout()

        self.graph: PickerGraphicsView = PickerGraphicsView(scene, parent=self)
        self.buttons_widget = AnimPickerButtonsWidget()

        main_layout.addWidget(self.graph)
        main_layout.addWidget(self.buttons_widget)

        self.setLayout(main_layout)
