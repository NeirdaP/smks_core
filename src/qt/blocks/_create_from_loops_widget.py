"""Create From Loops Ui Module."""
import smks_core.src.maya.nodes.dag.hierarchy
import smks_core.src.qt.widgets.combo_boxes.mirror_plane_combo_box
from smks_core.src.logging import LOGGER, SPACE
from qtpy import QtWidgets
from smks_core.src.python.properties import ctrl_property
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class CreateFromLoopsWidget(QtWidgets.QWidget):
    """Create From Loops."""

    # Read/wright properties
    # default value is defined in this class.
    loops_selection_seq = ctrl_property('loops_selection_seq', [])
    reselect_loop_idx = ctrl_property('reselect_loop_idx', 0)
    ups_selection_seq = ctrl_property('ups_selection_seq', [])
    reselect_up_idx = ctrl_property('reselect_up_idx', 0)

    # Read Only properties
    default_parent_items_state = ctrl_property(
        'default_parent_items_state', True)
    default_orient_items_state = ctrl_property(
        'default_orient_items_state', True)
    default_show_local_axis_state = ctrl_property(
        'default_show_local_axis_state', True)
    default_mirror_plane_index = ctrl_property('default_mirror_plane_index')

    def __init__(self, controller, *args, **kwargs):
        """Initialize Constructor."""
        super(CreateFromLoopsWidget, self).__init__(*args, **kwargs)
        self._controller = controller

        self.setLayout(QtWidgets.QVBoxLayout())

        grid_layout = QtWidgets.QGridLayout()
        layout_settings = (
            (
                'Loop',
                {
                    'buttons':
                    (
                        self._add_loop_selection,
                        self._remove_last_loop_selection,
                        self._reset_loop_selection,
                        self._reselect_loop_selection,
                    ),
                    'lines':
                    (
                        self.loops_selection_seq,
                        self.reselect_loop_idx
                    )
                }
            ),
            (
                'Up',
                {
                    'buttons':
                    (
                        self._add_up_selection,
                        self._remove_last_up_selection,
                        self._reset_up_selection,
                        self._reselect_up_selection,
                    ),
                    'lines':
                    (
                        self.ups_selection_seq,
                        self.reselect_up_idx
                    )
                }
            )
        )
        line_edits = []
        for row, (label_str, settings) in enumerate(layout_settings):
            column = 0
            label = QtWidgets.QLabel(label_str)
            grid_layout.addWidget(label, row, column)
            for callback, column in zip(
                    settings.get('buttons'),
                    (column + 1, column + 2, column + 3, column + 5)
            ):
                key = callback.__name__.split('_')[1]
                icon = SmartIcon(key)
                button = SmartButton(callback, icon, label=False)
                grid_layout.addWidget(button, row, column)

            for variable, column in zip(
                    settings.get('lines'), (column + 4, column + 6)
            ):
                line_edit = QtWidgets.QLineEdit()
                line_edit.setEnabled(False)
                grid_layout.addWidget(line_edit, row, column)
                line_edits.append(line_edit)

        LOGGER.debug(
            'line_edits: {}'.format(
                ['{}- {}'.format(SPACE, _) for _ in line_edits]))

        self.loops_selection_line = line_edits[0]
        self.ups_selection_line = line_edits[2]
        self.reselect_loop_line = line_edits[1]
        self.reselect_up_line = line_edits[3]

        # Option check boxes
        options_layout = QtWidgets.QHBoxLayout()

        check_boxes = []
        for label in ('Parent items', 'Orient items', 'Show local axis'):
            sub_layout = QtWidgets.QHBoxLayout()
            check_box = QtWidgets.QCheckBox()
            check_boxes.append(check_box)
            label = QtWidgets.QLabel(label)
            sub_layout.addWidget(check_box)
            sub_layout.addWidget(label)
            sub_layout.addStretch()
            options_layout.addLayout(sub_layout)
        self.parent_items_cb = check_boxes[0]
        self.orient_items_cb = check_boxes[1]
        self.show_local_axis_cb = check_boxes[2]

        # label = QtWidgets.QLabel('Mirror Plane')
        self.mirror_plane_combo_box = smks_core.src.qt.widgets.combo_boxes.mirror_plane_combo_box.MirrorPlaneComboBox()
        self.mirror_plane_combo_box.currentIndexChanged.connect(
            self._set_mirror_plane)
        options_layout.addWidget(self.mirror_plane_combo_box)

        # Create Placed Items button ------------------------------------------
        self.generate_items_from_loops_button = SmartButton(
            self._create_from_loops, icon=SmartIcon('loops'))
        # ---------------------------------------------------------------------

        self.layout().addLayout(grid_layout)
        self.layout().addLayout(options_layout)
        self.layout().addWidget(self.generate_items_from_loops_button)
        self.layout().addStretch()

        # self._initialize()

    @property
    def controller(self):
        return self._controller

    # Private Methods
    def _set_mirror_plane(self, index):
        self.mirror_plane_index = index
        LOGGER.debug('self.mirror_plane_index: {}'.format(
            self.mirror_plane_index))
        LOGGER.debug('self.mirror_plane: {}'.format(self.mirror_plane))

    def set_controller(self, controller):
        self._controller = controller
        self.parent_items_cb.setChecked(self.default_parent_items_state)
        self.orient_items_cb.setChecked(self.default_orient_items_state)
        self.show_local_axis_cb.setChecked(self.default_show_local_axis_state)
        self.controller.reselect_loop_idx = 0
        self.controller.reselect_up_idx = 0
        self.mirror_plane_combo_box.setCurrentIndex(
            self.default_mirror_plane_index)

        self._update_loops()
        self._update_reselect_loop_line()

        self._update_ups()
        self._update_reselect_up_line()

    # QCheckBox stateChanged callbacks
    def _orient_items(self, state):
        LOGGER.debug('State changed: {}'.format(state))
        self.orient_items = state
        LOGGER.info('self.controller.orient_items: {}'.format(
            self.orient_items))

    def _parent_items(self, state):
        LOGGER.debug('State changed: {}'.format(state))
        smks_core.src.maya.nodes.dag.hierarchy.parent_items = state
        LOGGER.info('self.controller.parent_items: {}'.format(
                smks_core.src.maya.nodes.dag.hierarchy.parent_items))

    def _show_local_axis(self, state):
        LOGGER.debug('State changed: {}'.format(state))
        self.controller.show_local_axis = state
        LOGGER.debug(
            'self.controller.show_local_axis: {}'.format(
                self.controller.show_local_axis))

    def _update_reselect_up_line(self):
        self.reselect_up_line.setText(str(self.reselect_up_idx + 1))

    def _update_reselect_loop_line(self):
        self.reselect_loop_line.setText(str(self.reselect_loop_idx + 1))
