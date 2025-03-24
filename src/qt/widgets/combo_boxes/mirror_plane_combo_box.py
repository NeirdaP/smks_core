from smks_core.src.logging import LOGGER
from smks_core.src.python.maths.constants import AXES_VEC, MIRROR_PLANES
from smks_core.src.python.properties import model_property
from smks_core.src.qt.widgets.combo_boxes.abstract_axis_combo_box import (
    AbstractAxisComboBox)
from smks_core.src.qt.widgets.combo_boxes.constants import RGB_COLORS


class MirrorPlaneComboBox(AbstractAxisComboBox):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.axes = ['none'] + list(MIRROR_PLANES)
        self.axes_vec = [None] + list(AXES_VEC)
        self.colors = list(((0, 0, 0),) + RGB_COLORS)
        self.set_items()

    mirror_plane_index = model_property('mirror_plane_index')
    mirror_plane = model_property('mirror_plane')

    def _set_mirror_plane_index(self, index):
        self.mirror_plane_index = index
        self.mirror_plane = self.get_axis_vec()
        LOGGER.info(f'self.mirror_plane: {self.mirror_plane}')

    def set_controller(self, controller):
        self._controller = controller

        self._set_mirror_plane_index(0)
        self.setCurrentIndex(self.mirror_plane_index)
        self.currentIndexChanged.connect(self._set_mirror_plane_index)
