from qtpy.QtCore import Qt
from qtpy.QtGui import QDoubleValidator, QIntValidator
from qtpy.QtWidgets import (QWidget, QVBoxLayout, QGridLayout, QLabel,
                            QLineEdit, QHBoxLayout, QCheckBox)

import smks_core.src.maya.animation.cmds
from smks_core.src.logging import LOGGER
from smks_core.src.maya.animation import get_anim_curves, offset_anim_curves

from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class TimeOffsetUiModel(object):
    def __init__(self):
        super(TimeOffsetUiModel, self).__init__()
        self.offset_time_range = True


class TimeOffsetWidget(QWidget):

    def __init__(self, model, parent=None):
        super().__init__(parent)

        self.model = model

        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        frames_layout = QGridLayout()

        # QLabels
        old_tooltip = 'Current frame you want to decay'
        old_frame_label = QLabel('Old')
        old_frame_label.setToolTip(old_tooltip)
        old_frame_label.setAlignment(Qt.AlignCenter)

        new_tooltip = 'New Frame you want to put the Old frame at'
        new_frame_label = QLabel('New')
        new_frame_label.setToolTip(new_tooltip)
        new_frame_label.setAlignment(Qt.AlignCenter)

        offset_tooltip = 'Time Offset Value (in Frames)'
        offset_label = QLabel('Offset')
        offset_label.setToolTip(offset_tooltip)
        offset_label.setAlignment(Qt.AlignCenter)
        offset_label.setDisabled(True)

        # QLineEdits
        if self.controller.allow_inter_frames:
            validator = QDoubleValidator()
            validator.setDecimals(2)
        else:
            validator = QIntValidator()
        self.old_frame_line = QLineEdit('1')
        self.old_frame_line.setToolTip(old_tooltip)
        self.old_frame_line.setValidator(validator)
        self.old_frame_line.textChanged.connect(self.old_frame_changed)

        self.new_frame_line = QLineEdit('1')
        self.new_frame_line.setToolTip(new_tooltip)
        self.new_frame_line.setValidator(validator)
        self.new_frame_line.textChanged.connect(self.new_frame_changed)

        callback = self.offset_time_range
        update_scene_range_layout = QHBoxLayout()
        name_parts = callback.__name__.split('_')
        nice_name = ' '.join([n.capitalize() for n in name_parts])
        update_scene_range_label = QLabel(nice_name)
        update_scene_range_check_box = QCheckBox()
        update_scene_range_check_box.setChecked(
            smks_core.maya.animation.cmds.offset_time_range)
        update_scene_range_check_box.stateChanged.connect(callback)

        update_scene_range_layout.addWidget(update_scene_range_check_box)
        update_scene_range_layout.addWidget(update_scene_range_label)
        update_scene_range_layout.addStretch()

        # button = QtWidgets.QPushButton('Apply Time Offset')
        # button.clicked.connect(self._apply_time_offset)
        # button.setToolTip(self._apply_time_offset.__doc__)

        button = SmartButton(self._apply_time_offset,
                             icon=SmartIcon('time', color='yellow'))

        self.offset_line = QLineEdit()
        self.offset_line.setToolTip(offset_tooltip)
        self.offset_line.setDisabled(True)

        frames_layout.addWidget(old_frame_label, 0, 0)
        frames_layout.addWidget(new_frame_label, 0, 1)
        frames_layout.addWidget(offset_label, 0, 2)

        frames_layout.addWidget(self.old_frame_line, 1, 0)
        frames_layout.addWidget(self.new_frame_line, 1, 1)
        frames_layout.addWidget(self.offset_line, 1, 2)

        layout.addLayout(frames_layout)
        layout.addLayout(update_scene_range_layout)
        layout.addWidget(button)

        self.setLayout(layout)

        self.initialize()

    def initialize(self):
        self.old_frame_line.setText(str(self.controller.old_frame))
        self.new_frame_line.setText(str(self.controller.new_frame))
        self.update_offset()

    def old_frame_changed(self, text):
        if text:
            self.controller.old_frame = int(text)
        else:
            self.controller.old_frame = 0
        self.update_offset()

    def new_frame_changed(self, text):
        if text:
            self.controller.new_frame = int(text)
        else:
            self.controller.new_frame = 0
        self.update_offset()

    def update_offset(self):
        offset_value = self.controller.new_frame - self.controller.old_frame
        plural = False
        if offset_value > 1:
            plural = True
        LOGGER.debug(
            'Time Offset is now of {} frame{}..'.format(
                offset_value, 's' * plural))
        self.offset_line.setText(str(offset_value))

    def offset_time_range(self, state):
        logger = LOGGER.getLogger('maya_tools.py_tools')
        smks_core.maya.animation.cmds.offset_time_range = state
        logger.debug(
            'self.controller.offset_time_range: {}'.format(
                    smks_core.maya.animation.cmds.offset_time_range))

    def _apply_time_offset(self):
        """Apply a time offset to every animation curve in the scene."""
        offset_value = float(self.offset_line.text())
        plural = False
        if offset_value > 1:
            plural = True

        # Get animation curves
        animation_curves = get_anim_curves()
        if not animation_curves:
            raise RuntimeError(
                'No animation curve could be found in the current scene.')
        curves_plural = False
        if len(animation_curves) > 1:
            curves_plural = True
        LOGGER.debug(
            'Applying a {} frame{} offset on {} animation curve{}..'
            .format(
                offset_value,
                's' * plural,
                len(animation_curves),
                's' * curves_plural))
        offset_anim_curves(animation_curves, offset_value)
        if smks_core.maya.animation.cmds.offset_time_range:
            smks_core.offset_time_range(offset_value)
