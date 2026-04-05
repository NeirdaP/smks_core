from qtpy.QtWidgets import QHBoxLayout, QCheckBox, QLabel
from smks_core.src.smks_utils.python.properties import model_property


class LocalAxesLayout(QHBoxLayout):
    def __init__(self):
        super().__init__()
        self._controller = None

        self.show_local_axes_cb = QCheckBox()
        tooltip = 'Activate the Local Rotation Axes display for newly ' \
                  'created items.'
        self.show_local_axes_cb.setToolTip(tooltip)
        self.addWidget(self.show_local_axes_cb)
        label = QLabel('Show Local Axes')
        label.setToolTip(tooltip)
        self.addWidget(label)

        self.addStretch()

    @property
    def controller(self):
        return self._controller

    @property
    def model(self):
        return self.controller.model

    show_local_axes = model_property('show_local_axes', None)

    def set_show_local_axes(self, state):
        self.show_local_axes = bool(state)
        self.controller.print_model()

    def set_controller(self, controller):
        self._controller = controller

        self.show_local_axes = True
        self.show_local_axes_cb.setChecked(self.show_local_axes)
        self.set_show_local_axes(self.show_local_axes)
        self.show_local_axes_cb.stateChanged.connect(self.set_show_local_axes)
