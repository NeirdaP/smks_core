from smks_core.src.smks_utils.logging import LOGGER
from qtpy.QtWidgets import QWidget, QVBoxLayout

from smks_core.src.pymel.core.create_placed_item import (
    create_replace_locators)
from smks_core.src.maya.rigging.scale_tools import get_scale_from_frames
from smks_core.src.pymel.core.nodes.dag.utils import snap_by_name_pattern
from smks_core.src.smks_utils.python.properties import ctrl_property
from smks_core.src.qt.blocks.item_input_widget import ItemInputWidget
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class XformsWidget(QWidget):
    """
    Xforms Widget
    """

    default_ref_frame = ctrl_property('default_ref_frame')
    default_scaled_frame = ctrl_property('default_scaled_frame')
    default_center_item = ctrl_property('default_center_item')

    def __init__(self, controller, *args, **kwargs):

        super().__init__(*args, **kwargs)
        self.controller = controller

        self.setLayout(QVBoxLayout())

        v_layout = QVBoxLayout()

        LOGGER.debug('Creating ref_frame_holder')
        LOGGER.debug('self.default_ref_frame: {}'.format(
            self.default_ref_frame))
        self.ref_frame_holder = ItemInputWidget(label='Ref Frame',
                                                transform_type='frame')

        LOGGER.debug('Creating scaled_frame_holder')
        self.scaled_frame_holder = ItemInputWidget(label='Scaled Frame',
                                                   transform_type='frame')

        LOGGER.debug('Creating center_item_holder')
        self.center_item_holder = ItemInputWidget(label='Center item',
                                                  transform_type='transform')

        v_layout.addWidget(self.ref_frame_holder)
        v_layout.addWidget(self.scaled_frame_holder)
        v_layout.addWidget(self.center_item_holder)
        self.layout().addLayout(v_layout)

        settings = (
            (self._get_scale_from_frames, 'get_scale'),
            (self._create_replace_locators, 'locator'),
            (self._constrain_matching_items, 'constraint'))
        for callback, icon in settings:
            button = SmartButton(callback, icon=SmartIcon(icon))
            self.layout().addWidget(button)

        self.layout().addStretch()

        self._initialize()

    @property
    def ref_frame(self):
        return self.ref_frame_holder.get()

    @property
    def scaled_frame(self):
        return self.scaled_frame_holder.get()

    @property
    def center_item(self):
        return self.center_item_holder.get()

    def _initialize(self):
        self.ref_frame_holder.set(self.default_ref_frame)
        self.scaled_frame_holder.set(self.default_scaled_frame)
        LOGGER.debug('self.default_center_item: {}'.format(
            self.default_center_item))
        self.center_item_holder.set(self.default_center_item)

    def _get_scale_from_frames(self):
        """Get scale ratio from a vertex position at two different frames."""
        if not self.selected_vertices:
            LOGGER.error('Select vertices first.')
            return False
        vertex = self.selected_vertices[0]
        LOGGER.debug('vertex: {}'.format(vertex))
        get_scale_from_frames(vertex, self.ref_frame, self.scaled_frame,
                              self.center_item)

    def _create_replace_locators(self):
        create_replace_locators(self.selected_transforms)

    def _constrain_matching_items(self):
        if not self.selected_transforms:
            raise RuntimeError('Nothing selected.')
        snap_by_name_pattern(constraint=True, force_unlock=True,
                             delete_const=False)
