# Qtpy
from qtpy.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                               QCheckBox)

# Core
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya
from smks_core.src.maya.core.nodes.constraints.tools.cmds import mass_constraint

# Core - Qt
from smks_core.src.qt.widgets.buttons.expanding_button import ExpandingButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon

# Core - Python
from smks_core.src.smks_utils.python.functions import get_tool_tip_from_function


class MassConstrainUiModel(object):
    """Mass Constrain Ui Model."""

    def __init__(self):
        super().__init__()
        self.parent_constraint = True
        self.orient_constraint = False
        self.point_constraint = False
        self.scale_constraint = False

        self.constrained_objects = []
        self.control_object = ''
        self.leader_object = []
        self.world_leader_state = False
        self.maintain_offset = 2


class MassConstrainWidget(QWidget):
    """Constraint Switch."""

    @staticmethod
    def _get_nice_name_parts(text):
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
            return str('- {}'.format('\n- '.join(input_var)))
        else:
            return str(input_var)

    @classmethod
    def _update_line(cls, q_line_edit, variable):
        q_line_edit.setText(cls._get_line_text(variable))
        tool_tip = cls._get_tool_tip(variable)
        if tool_tip:
            q_line_edit.setToolTip(tool_tip)

    def __init__(self, model, parent=None):
        """Constructor."""
        super().__init__(parent)

        self.model = model

        # Qt ##################################################################
        layout = QVBoxLayout()

        # Constraint Type
        settings = (
            (self._update_model_parent, self.controller.parent_constraint),
            (self._update_model_orient, self.controller.orient_constraint),
            (self._update_model_point, self.controller.point_constraint),
            (self._update_model_scale, self.controller.scale_constraint))
        constraint_types_layout = QHBoxLayout()
        # constraint_types_layout.addWidget(
        #     QtWidgets.QLabel('Constraint Type(s): '))
        for callback, model_variable in settings:
            constraint_type_layout = QHBoxLayout()
            label = QLabel(callback.__name__.split('_')[-1].capitalize())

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
        layout.addLayout(constraint_types_layout)

        maintain_offset_layout = QHBoxLayout()
        maintain_offset_check_box = QCheckBox()

        maintain_offset_check_box.setChecked(self.controller.maintain_offset)
        maintain_offset_check_box.stateChanged.connect(
            self._update_maintain_offset)
        maintain_offset_label = QLabel('Maintain Offset')

        maintain_offset_layout.addWidget(maintain_offset_check_box)
        maintain_offset_layout.addWidget(maintain_offset_label)

        maintain_offset_layout.addStretch()

        # Add Constraint Switch Button
        callback = self._mass_constrain_items
        add_constraint_switch_button = ExpandingButton(
                icon=SmartIcon('constraint', 'yellow'),
                callback=callback)
        # nice_name = ' '.join(self._get_nice_name_parts(callback.__name__))

        layout.addLayout(maintain_offset_layout)
        layout.addWidget(add_constraint_switch_button)
        layout.addStretch()

        self.setLayout(layout)
        #######################################################################

    def _update_model_parent(self, state):
        self.controller.parent_constraint = state

    def _update_model_orient(self, state):
        self.controller.orient_constraint = state

    def _update_model_point(self, state):
        self.controller.point_constraint = state

    def _update_model_scale(self, state):
        self.controller.scale_constraint = state

    def _update_maintain_offset(self, state):
        self.controller.maintain_offset = state
        LOGGER.debug(
            'self.controller.maintain_offset: {}'.format(
                self.controller.maintain_offset))

    def _mass_constrain_items(self):
        """
        Mass Constain Items:

        Select all follower items you want to constrain and a leader item last.
        """
        mass_constraint(parentConstraint=self.controller.parent_constraint,
                        pointConstraint=self.controller.point_constraint,
                        orientConstraint=self.controller.orient_constraint,
                        scaleConstraint=self.controller.scale_constraint,
                        maintainOffset=self.controller.maintain_offset)
