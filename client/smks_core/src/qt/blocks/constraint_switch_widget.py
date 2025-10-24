from qtpy.QtWidgets import (QGroupBox, QVBoxLayout, QHBoxLayout, QLabel,
                               QCheckBox, QGridLayout, QLineEdit, QPushButton,
                               QComboBox)

from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER

from smks_core.src.maya.rigging.constraint_switches import (
    add_constraint_switch)
from smks_core.src.maya.pymel_scene import get_selected_transforms
from smks_core.src.smks_utils.python.properties import ctrl_property
from smks_core.src.qt.widgets.buttons.expanding_button import ExpandingButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon
from smks_core.src.smks_utils.python.functions import get_tool_tip_from_function


class ConstraintSwitchWidget(QGroupBox):
    """Add Constraint Switch."""

    parent_constraint_state = ctrl_property('parent_constraint_state')
    orient_constraint_state = ctrl_property('orient_constraint_state')
    point_constraint_state = ctrl_property('point_constraint_state')
    scale_constraint_state = ctrl_property('scale_constraint_state')
    control_object = ctrl_property('control_object', '')
    constrained_objects = ctrl_property('constrained_objects', [])
    leader_items = ctrl_property('leader_items', [])
    leader = ctrl_property('leader', 0)

    @staticmethod
    def get_nice_name_parts(text):
        return [n.capitalize() for n in text.split('_')]

    @staticmethod
    def _get_line_text(input_var):
        output_string = ''
        if type(input_var) is list:
            amount = 0
            plural = False
            if input_var:
                amount = len(input_var)
                if amount > 1:
                    plural = True
            output_string = '{} object{}'.format(amount, 's' * plural)
        else:
            output_string = str(input_var).split('|')[-1]
        return output_string

    @staticmethod
    def _get_tool_tip(input_var):
        if type(input_var) is list:
            # get rid of pymel type by forcing type to str()
            str_input_list = [str(_) for _ in input_var]
            return str('- {}'.format('\n- '.join(str_input_list)))
        else:
            return str(input_var)

    @classmethod
    def _update_line(cls, q_line_edit, variable):
        # valid_types = (str, unicode, list)
        # if type(variable) not in valid_types:
        #     raise TypeError(
        #         'variable should be of type {}, got {}'.format(
        #             valid_types, type(variable)))
        q_line_edit.setText(cls._get_line_text(variable))
        tool_tip = cls._get_tool_tip(variable)
        if tool_tip:
            q_line_edit.setToolTip(tool_tip)

    def __init__(self, controller, title='Constraint Switch', *args, **kwargs):
        super().__init__(title, *args, **kwargs)
        self.controller = controller

        # Qt ##################################################################
        self.setLayout(QVBoxLayout())

        # Constraint Type
        settings = (
            (self._update_model_parent, self.parent_constraint_state),
            (self._update_model_orient, self.orient_constraint_state),
            (self._update_model_point, self.point_constraint_state),
            (self._update_model_scale, self.scale_constraint_state),
        )
        constraint_types_layout = QHBoxLayout()
        constraint_types_layout.addWidget(
            QLabel('Constraint Type(s): '))
        for callback, model_variable in settings:
            constraint_type_layout = QHBoxLayout()
            label = QLabel(
                callback.__name__.split('_')[-1].capitalize())

            label.setToolTip(get_tool_tip_from_function(callback))

            check_box = QCheckBox()
            check_box.setChecked(model_variable)
            check_box.stateChanged.connect(callback)
            check_box.setToolTip(get_tool_tip_from_function(callback))

            constraint_type_layout.addWidget(check_box)
            constraint_type_layout.addWidget(label)
            constraint_type_layout.addStretch()
            constraint_types_layout.addLayout(constraint_type_layout)
        constraint_types_layout.addStretch()
        self.layout().addLayout(constraint_types_layout)

        # Item inputs
        grid_layout = QGridLayout()
        callbacks = (
            (self._update_constrained_objects,
             self._constrained_objects),
            (self._update_control_object, self.control_object),
            (self._update_leader_objects, self.leader_items),
        )
        lines = []
        for row, (callback, model_variable) in enumerate(callbacks):
            nice_name = ' '.join(
                self.get_nice_name_parts(callback.__name__)[2:])
            label = QLabel(nice_name)
            label.setToolTip(get_tool_tip_from_function(callback))

            line = QLineEdit(self._get_line_text(model_variable))
            line.setToolTip(get_tool_tip_from_function(callback))

            button = QPushButton('<<')
            button.clicked.connect(callback)
            button.setToolTip(get_tool_tip_from_function(callback))

            grid_layout.addWidget(label, row, 0)
            grid_layout.addWidget(line, row, 1)
            grid_layout.addWidget(button, row, 2)

            lines.append(line)

        # Add World Leader
        world_leader_layout = QHBoxLayout()
        world_leader_label = QLabel('Add World Leader')
        self.world_leader_check_box = QCheckBox()
        LOGGER.debug('self.world_leader_state: {}'.format(
            self.world_leader_state))
        self.world_leader_check_box.setChecked(self.world_leader_state)
        self.world_leader_check_box.stateChanged.connect(
            self._update_world_leader)

        world_leader_layout.addWidget(self.world_leader_check_box)
        world_leader_layout.addWidget(world_leader_label)

        grid_layout.addLayout(world_leader_layout, row - 1, 3)

        self.constrained_objects_line = lines[0]
        self.control_object_line = lines[1]
        self.leader_objects_line = lines[2]

        # Default Master
        default_leader_label = QLabel('Default Leader')

        self.default_leader_combo_box = QComboBox()
        self.default_leader_combo_box.currentIndexChanged.connect(
            self._update_default_leader)

        grid_layout.addWidget(default_leader_label, row, 0)
        grid_layout.addWidget(self.default_leader_combo_box, row, 1)

        maintain_offset_layout = QHBoxLayout()
        maintain_offset_check_box = QCheckBox()

        maintain_offset_check_box.setChecked(self.maintain_offset)
        maintain_offset_check_box.stateChanged.connect(
            self._update_maintain_offset)
        maintain_offset_label = QLabel('Maintain Offset')

        maintain_offset_layout.addWidget(maintain_offset_check_box)
        maintain_offset_layout.addWidget(maintain_offset_label)

        maintain_offset_layout.addStretch()

        # Add Constraint Switch Button
        callback = self._add_constraint_switch
        add_constraint_switch_button = ExpandingButton(
                icon=SmartIcon('constraint_switch'), callback=callback)

        horizontal_layout = QHBoxLayout()
        horizontal_layout.addLayout(grid_layout)
        self.layout().addLayout(horizontal_layout)
        self.layout().addLayout(maintain_offset_layout)
        self.layout().addWidget(add_constraint_switch_button)
        self.layout().addStretch()
        #######################################################################

        self._initialize()

    # @property
    # def leader_items(self):
    #     self.default_leader_combo_box.addItems(items)
    #     return []

    # leader_items
    #
    # @property
    # def constrained_objects(self):
    #     return self.
    #
    # @property
    # def control_object(self):
    #     return self.
    #
    # @property
    # def maintain_offset(self):
    #     return self.

    def _update_default_leader_combo_box(self):
        self.default_leader_combo_box.clear()
        items = [i.split('|')[-1] for i in self.leader_items]
        self.default_leader_combo_box.addItems(items)

    def _update_constrained_objects_line(self):
        self._update_line(
            self.constrained_objects_line, self.constrained_objects)

    def _update_control_object_line(self):
        self._update_line(
            self.control_object_line, self.control_object)

    def _update_leader_objects_line(self):
        self._update_line(self.leader_objects_line, self.leader_items)
        self._update_default_leader_combo_box()

    def _initialize(self):
        self._update_constrained_objects_line()
        self._update_control_object_line()
        self._update_world_leader()
        self._update_leader_objects_line()

    def _update_model_parent(self, state):
        self.parent_constraint = state

    def _update_model_orient(self, state):
        self.orient_constraint = state

    def _update_model_point(self, state):
        self.point_constraint = state

    def _update_model_scale(self, state):
        self.scale_constraint = state

    def _update_control_object(self):
        '''
        Item that will hold the enum attribute that allows the switching
        '''
        control_objects = get_selected_transforms()
        if control_objects:
            if len(control_objects) > 1:
                LOGGER.warning(
                    'More than one objects are selected, but only one control '
                    'object at a time can be provided. Only the first selected'
                    ' object will be used.')
            self.control_object = control_objects[0]
            self._update_control_object_line()
            # self.control_object_line.setToolTip(self.control_object)

    def _update_constrained_objects(self):
        constrained_objects = get_selected_transforms()
        if constrained_objects:
            self.constrained_objects = constrained_objects
        self._update_constrained_objects_line()

    def _update_leader_objects(self):
        """
        Update the leader_objects list property
        :return:
        :rtype:
        """
        leader_objects = self.selected_transforms
        if not leader_objects:
            LOGGER.error('Please select some leader objects first.')
            return False
        for constrained_object in self.constrained_objects:
            if constrained_object in leader_objects:
                LOGGER.warning(
                    "constrained_object '{}' can not be its own leader."
                    .format(self.constrained_object))
                leader_objects.remove(constrained_object)

        self.leader_objects = leader_objects
        self._update_world_leader()
        self._update_leader_objects_line()

    def _update_world_leader(self, state=None):
        """
        Update the leader_objects list property considering the given state
        of world_leader_check_box
        :param state: state signal passed from self.world_leader_check_box
        :type state: bool
        :return:
        :rtype:
        """
        world_leader = 'World'
        if state is None:
            state = self.world_leader_check_box.isChecked()
        if state and world_leader not in self.leader_items:
            LOGGER.debug('Adding World leader...')
            self.leader_items.insert(0, world_leader)
        elif not state and world_leader in self.leader_items:
            LOGGER.debug('Removing World leader...')
            self.leader_items.remove(world_leader)
        self.world_leader_state = state
        LOGGER.debug('self.world_leader_state: {}'.format(
            self.world_leader_state))
        self._update_leader_objects_line()

    def _update_default_leader(self, index):
        self.default_leader = index
        LOGGER.debug('self.default_leader is now: {}'.format(
            self.default_leader))

    def _update_maintain_offset(self, state):
        self.maintain_offset = state
        LOGGER.debug('self.maintain_offset: {}'.format(self.maintain_offset))

    def _add_constraint_switch(self):
        LOGGER.debug('Adding constraint switch of type(s):')

        # Constraint Type(s)
        constraint_types = []
        variables = (
            ('parent', self.parent_constraint),
            ('orient', self.orient_constraint),
            ('point', self.point_constraint),
            ('scale', self.scale_constraint),
        )
        for label, variable in variables:
            if variable:
                LOGGER.debug('{}- {}'.format(SPACE, label))
                constraint_types.append(label)

        # Constrained Objects
        LOGGER.debug('self.constrained_objects:')
        for constrained_object in self.constrained_objects:
            LOGGER.debug('{}- {}'.format(SPACE, constrained_object))

        # Control Object
        LOGGER.debug('self.control_object:')
        LOGGER.debug('{}- {}'.format(SPACE, self.control_object))

        # Leader Objects
        LOGGER.debug('self.leader_objects:')
        for leader_object in self.leader_items:
            LOGGER.debug('{}- {}'.format(SPACE, leader_object))

        # Default Leader Index
        LOGGER.debug('self.default_leader:')
        LOGGER.debug('{}- {}'.format(SPACE, self.default_leader))

        LOGGER.debug(
            'self.leader_objects (before):')
        for leader_object in self.leader_items:
            LOGGER.debug('{}- {}'.format(SPACE, leader_object))
        add_constraint_switch(constraint_types=constraint_types,
                              leader_items=self.leader_items,
                              constrained_items=self.constrained_objects,
                              control_object=self.control_object,
                              default_leader_index=self.default_leader,
                              maintain_offset=self.maintain_offset)
        LOGGER.debug('self.leader_objects (after):')
        for leader_object in self.leader_items:
            LOGGER.debug('{}- {}'.format(SPACE, leader_object))
