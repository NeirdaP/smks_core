# Core - Maya
from smks_core.src.maya.core.nodes.constraints.tools.pymel import matrix_constraint

# Core - Pymel
from smks_core.src.pymel.core.nodes import get_selected_transforms

# Core - Qt
from smks_core.src.qt import decorators
from smks_core.src.qt.dialogs.matrix_constraint_dialog._model import (
    MatrixConstraintModel)
from smks_core.src.qt.dialogs.matrix_constraint_dialog._view import (
    MatrixConstraintView)
from smks_core.src.qt.observer_pattern import connect_signals_to_slots


class MatrixConstraintController:

    def __init__(self,
                 model: MatrixConstraintModel,
                 view: MatrixConstraintView):
        self._model = model
        self.view = view

        signals_to_slots = {
            view.matrix_constraint_clicked: self._matrix_constraint
        }
        connect_signals_to_slots(signals_to_slots)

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
    def maintain_offset(self) -> bool:
        return self.model

    @property
    def selected_transforms(self):
        return get_selected_transforms()

    @decorators.show_error_dialog
    def _matrix_constraint(self):
        matrix_constraint(self.leader, self.followers)
