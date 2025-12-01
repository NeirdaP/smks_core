from qtpy.QtCore import Qt
from qtpy.QtGui import QValidator
from qtpy.QtWidgets import QLineEdit, QCompleter

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.core.nodes.naming.utils import get_short_name
from smks_core.src.smks_utils.python.dicts import get_dict_key_from_value
from smks_core.src.qt.colors.enums import HexaColor


class CompleterValidator(QValidator):
    def __init__(self, completer, parent=None):
        super().__init__(parent)
        self.completer = completer

    def validate(self, input_text, pos):
        if input_text in self.completer.model().stringList():
            return self.Acceptable, input_text, pos
        return self.Invalid, input_text, pos


class MissingLineEdit(QLineEdit):
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setStyleSheet(f"background-color: {HexaColor.YELLOW}; "
                           f"color: {HexaColor.BLACK}")


class SceneJointsCompleter(QCompleter):
    def __init__(self, scene_joints):
        super().__init__(scene_joints)
        completer = QCompleter(scene_joints)
        completer.setCompletionMode(QCompleter.PopupCompletion)
        # Case-insensitive completion
        completer.setCaseSensitivity(Qt.CaseInsensitive)


class RemapLineEdit(QLineEdit):
    """
    Custom QLineEdit that take a missing influence name, a list of scene
    joints and an optional parent as arguments and can return a mapping_dict
    of the form: {<missing_influence>: <remapped_influence>}
    """
    def __init__(self, missing_influence, scene_joints,
                 remapped_influence: str=None, parent=None):
        """

        Args:
            missing_influence:
            scene_joints:
            remapped_influence: Optional remapped influence (if loading a
            remap dict.)
            parent:
        """
        super().__init__('', parent=parent)
        self._missing_influence = missing_influence
        self._scene_joints = scene_joints

        self.joints_long = scene_joints
        self.joints_short = [get_short_name(jnt) for jnt in self.joints_long]
        self.long_to_short = {jnt_long: jnt_short for jnt_long, jnt_short in
                              zip(self.joints_long, self.joints_short)}

        completer = SceneJointsCompleter(self.joints_short)
        self.setCompleter(completer)

        if remapped_influence:
            remapped_influence_short = get_short_name(remapped_influence)
            self.setText(remapped_influence_short)

        # Connect the editingFinished signal to the update_style function
        self.textChanged.connect(self.update_line_edit_style)

    @property
    def scene_joints(self) -> list:
        return self._scene_joints

    @property
    def missing_influence(self) -> str:
        return self._missing_influence

    def update_line_edit_style(self):
        text = self.text()

        LOGGER.info(f'text: {text}')
        if text in self.joints_short:
            self.setStyleSheet(f"background-color: {HexaColor.GREEN};"
                               f"color: {HexaColor.BLACK}")
        else:
            self.setStyleSheet("")

    def get_mapping_dict(self) -> dict:
        """
        Return the mapping dict for a single missing influence.
        Returns:
            dict of the form {<missing_influence>: <remapped_influence>}
        """
        joint_short = self.text()
        joint_long = get_dict_key_from_value(self.long_to_short, joint_short)
        return {self.missing_influence: joint_long}
