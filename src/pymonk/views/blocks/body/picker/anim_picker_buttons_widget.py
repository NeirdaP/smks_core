from smks_core.src.pymonk.core.maya.limb_part_tools.anims.display import (
    set_level_of_detail_recursively)
from smks_core.src.qt.blocks.layouts.utils import add_grid_layout
from smks_core.src.pymonk.views.widgets.lod_slider import LodSlider
from smks_core.src.pymonk.views.blocks._abstract_buttons_widget import (
    AbstractButtonsWidget)


class AnimPickerButtonsWidget(AbstractButtonsWidget):

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        self.lod_slider = LodSlider()
        self.lod_slider.setValue(3)

        grid_layout = add_grid_layout([('Lod', self.lod_slider),])
        self.layout().addLayout(grid_layout)

    def set_controller(self, ctrl):
        super().set_controller(ctrl)

        self.lod_slider.valueChanged.connect(set_level_of_detail_recursively)
        self.lod_slider.setToolTip('Adjust the Level of Detail')
