from qtpy.QtCore import Qt
from qtpy.QtWidgets import (QVBoxLayout, QGroupBox, QGridLayout, QLabel,
                               QHBoxLayout)

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.pymel.core._old_guide_utils import (guide_items, unguide_items,
                                                       guide_item)
from smks_core.src.maya.rigging.orient import reorient_items
from smks_core.src.qt.dialogs.maya_widget import MayaWidget
from smks_core.src.qt import decorators
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.combo_boxes.axis_combo_box import AxisComboBox
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon

from smks_core.src.pymel.core.nodes.selection import get_selected_transforms


class GuidesWidget(MayaWidget):
    """Generate From Curve Ui Class."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Guides_Dialog'

    def __init__(self, model=None):
        """Constructor."""
        self.model = model

        super().__init__()

        self.setObjectName(self.__class__.ui_name)
        self.setWindowTitle(self.__class__.ui_name)

        layout = QVBoxLayout()
        # layout.setContentsMargins(0, 0, 0, 0)
        # layout.setSpacing(0)

        # Options
        option_group = QGroupBox('Options')
        options_layout = QGridLayout()
        option_group.setLayout(options_layout)

        axis_combo_boxes = []
        for i, param in enumerate(['aim', 'up']):
            label = QLabel(param)
            label.setAlignment(Qt.AlignCenter)
            axis_combo_box = AxisComboBox()

            options_layout.addWidget(label, 0, i)
            options_layout.addWidget(axis_combo_box, 1, i)
            axis_combo_boxes.append(axis_combo_box)
        self.aim_combo_box, self.up_combo_box = axis_combo_boxes

        # Button
        btns = []
        btn_callbacks = (
            self._guide_item, self._guide_items, self._unguide_items,
            self._orient_item)
        for callback in btn_callbacks:
            icon_name_parts = callback.__name__.split('_')
            icon_name = '_'.join(icon_name_parts[1:])
            LOGGER.info(f"icon_name = '{icon_name}'")
            btn = SmartButton(icon=SmartIcon(icon_name), callback=callback)
            btns.append(btn)

        guide_item_btn, guide_items_btn, unguide_items_btn, orient_btn = btns

        guide_layout = QHBoxLayout()
        guide_layout.addWidget(guide_item_btn)
        guide_layout.addWidget(guide_items_btn)

        layout.addWidget(option_group)
        layout.addLayout(guide_layout)
        layout.addWidget(unguide_items_btn)
        layout.addWidget(orient_btn)
        self.setLayout(layout)

    @property
    def selected_transforms(self):
        return get_selected_transforms()

    @property
    def aim_axis_vec(self):
        return self.aim_combo_box.get_axis_vec()

    @property
    def up_axis_vec(self):
        return self.up_combo_box.get_axis_vec()

    @decorators.show_error_dialog
    def _guide_item(self):
        """
        Guide single item toward another guide. Ideal for clavicles or
        metacarpals
        """
        guide_item(*self.selected_transforms, aim_axis=self.aim_axis_vec,
                   up_axis=self.up_axis_vec)

    @decorators.show_error_dialog
    def _guide_items(self):
        """
        Guide multiple items in a single chain. Ideal for limbs like Spine,
        Arms, Legs, Fingers or Tails
        """
        guide_items(self.selected_transforms, aim_axis=self.aim_axis_vec,
                    up_axis=self.up_axis_vec)

    @decorators.show_error_dialog
    def _unguide_items(self):
        """Unguide selected items"""
        unguide_items(self.selected_transforms)

    @decorators.show_error_dialog
    def _orient_item(self):
        """
        Orient first selected item to aim toward second selected item along his
        aim_axis and point toward third selected item along his up axis.
        """
        reorient_items(*self.selected_transforms, aim_axis=self.aim_axis_vec,
                       up_axis=self.up_axis_vec)
