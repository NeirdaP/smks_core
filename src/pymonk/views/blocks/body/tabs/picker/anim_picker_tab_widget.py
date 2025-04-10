from supa.lib.py_tools.features.pymonk.view.body.tabs._abstract_tab_widget\
    import AbstractTabWidget
from supa.lib.py_tools.features.pymonk.view.body.tabs.picker.\
    anim_picker_buttons_widget import AnimPickerButtonsWidget
from supa.lib.py_tools.features.pymonk.view.body.tabs.picker.\
    picker_graphics_view import PickerGraphicsView


class AnimPickerTabWidget(AbstractTabWidget):
    tab_label = 'Picker'

    def __init__(self, scene, parent=None):
        super().__init__(parent=parent)

        self.graph: PickerGraphicsView = PickerGraphicsView(scene, parent=self)
        self.buttons_widget = AnimPickerButtonsWidget()

        self.layout().addWidget(self.graph)
        self.layout().addWidget(self.buttons_widget)
