# Qtpy
from qtpy.QtWidgets import QCheckBox, QVBoxLayout

# Core - Maya
from smks_core.src.maya.nodes.constraints.tools.pymel import matrix_constraint
from smks_core.src.pymel.core.nodes.selection import get_selected_transforms

# Core - Qt
from smks_core.src.qt import decorators
from smks_core.src.qt.dialogs.maya_widget import MayaWidget
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class MatrixConstraintWidget(MayaWidget):
    """
    Perform a MatrixConstraint between selected items. Select leader item
    first and follower items last.
    """

    ui_name = 'Matrix Constraint'

    def __init__(self):
        """Constructor."""
        super().__init__()

        layout = QVBoxLayout()

        self.mo_check_box = QCheckBox('Maintain offset')
        button = SmartButton(self._matrix_constraint,
                             icon=SmartIcon('constraint', color='yellow'))

        for _ in (self.mo_check_box, button):
            layout.addWidget(_)
        self.setLayout(layout)

    @property
    def selected_transforms(self):
        return get_selected_transforms()

    @property
    def leader(self):
        if not self.selected_transforms:
            raise RuntimeError('Please select at least 2 transforms')
        return self.selected_transforms[0]

    @property
    def followers(self):
        if not self.selected_transforms:
            raise RuntimeError('Please select at least 2 transforms')
        if len(self.selected_transforms) < 2:
            raise RuntimeError('Please select at least 2 transforms')
        return self.selected_transforms[1:]

    @property
    def maintain_offset(self):
        return self.mo_check_box.isChecked()

    @decorators.show_error_dialog
    def _matrix_constraint(self):
        matrix_constraint(self.leader, self.followers)
