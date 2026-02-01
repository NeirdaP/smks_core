# Core - Qt
from smks_core.src.qt.dialogs.matrix_constraint_dialog._controller import (
    MatrixConstraintController)
from smks_core.src.qt.dialogs.matrix_constraint_dialog._model import (
    MatrixConstraintModel)
from smks_core.src.qt.dialogs.matrix_constraint_dialog._view import (
    MatrixConstraintView)
from smks_core.src.qt.widgets.maya_widget import MayaWidget


class MatrixConstraintMayaWidget(MayaWidget):
    """
    Perform a MatrixConstraint between selected items. Select leader item
    first and follower items last.
    """
    ui_name = 'MatrixConstraintWidget'

    def __init__(self):
        """Constructor."""
        super().__init__()
        self._model = MatrixConstraintModel()
        self._view = MatrixConstraintView(parent=self)
        self._controller = MatrixConstraintController(self._model, self._view)
