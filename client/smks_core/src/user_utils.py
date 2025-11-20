# Standard libraries
from pathlib import Path
from typing import Optional

# Qtpy
from qtpy.QtWidgets import QWidget

# Core
from smks_core.src.exceptions import UserCancelledError
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya
from smks_core.src.maya.rigging.smart_create import Mode
from smks_core.src.maya.ui.dialogs import file_dialog
from smks_core.src.maya.ui.enums import FileMode

# Core - Pipe
from smks_core.src.pipe.enums import DataTypesExtension, TaskType

# Core - Qt
from smks_core.src.qt.dialogs.choice_dialog import RoundedChoiceDialog
from smks_core.src.qt.dialogs.confirm_dialog import RoundedConfirmDialog
from smks_core.src.qt.dialogs.creation_mode_dialog import CreationModeDialog
from smks_core.src.qt.dialogs.input_dialogs.file_path_input_dialog import (
    FilePathInputDialog)
from smks_core.src.qt.dialogs.input_dialogs.name_input_dialog import (
    NameInputDialog)
from smks_core.src.qt.dialogs.input_dialogs.rigging_name_input_dialog import (
    RiggingNameInputDialog)
from smks_core.src.qt.dialogs.task_type_selection_dialog import (
    TaskTypeSelectionDialog)


def get_existing_skin_file_path_from_user(
        starting_directory) -> Optional[Path]:
    """Ask User to select an existing skin file path"""
    user_choice = file_dialog(FileMode.SINGLE_EXISTING_FILE,
                              file_filter=f'*{DataTypesExtension.SKIN}',
                              starting_directory=starting_directory)
    LOGGER.info(f'user_choice: {user_choice}')
    if not user_choice:
        return
    user_file_path = user_choice
    LOGGER.info(f'Returning user_file_path to: {user_file_path}')
    return user_file_path


def get_existing_directory_from_user(starting_directory) -> Optional[Path]:
    user_choice = file_dialog(FileMode.DIR_NAME,
                              # file_filter=f'*{DataTypesExtension.SKIN}',
                              starting_directory=starting_directory)
    LOGGER.info(f'user_choice: {user_choice}')
    if not user_choice:
        return
    user_file_path = user_choice
    LOGGER.info(f'Returning user_directory_path to: {user_file_path}')
    return user_file_path


def get_task_type_from_user(parent=None) -> TaskType:
    LOGGER.info('Getting task type from user...')
    dialog = TaskTypeSelectionDialog(parent=parent)
    choice_index = dialog.exec_()
    LOGGER.info(f'choice_index: {choice_index}')
    user_defined_task_type = list(TaskType)[choice_index]
    LOGGER.info(f'user_defined_task_type: {user_defined_task_type}')
    return user_defined_task_type


def get_name_from_user(prefilled: str=None, entry_type=None,
                       parent: QWidget=None) -> str:
    """
    Run an InputDialog to ask the User to type a name
    Args:
        prefilled: optional text value. Defaults to ''.
        entry_type: optional entry type. Defaults to 'name'.
        parent: optional parent widget. Defaults to None

    Returns:
        User defined name.
    """
    if prefilled is None:
        prefilled = ''

    if entry_type is None:
        entry_type = 'name'

    name_dialog = NameInputDialog(title=entry_type.capitalize(),
                                  label_text=f'Enter {entry_type}',
                                  text_value=prefilled, parent=parent)
    if name_dialog.exec_():
        name = name_dialog.textValue()
        return name
    else:
        raise NameError(f'Unable to get {entry_type} from user.')


def get_file_override_user_confirm(destination_file_path):
    message = (f'destination_file_path already exists:\n'
               f'{destination_file_path}\n\n'
               f'Do you want to override it?')
    get_user_confirm(message)


def get_user_choice(message: str) -> bool:
    # confirm_dialog = ConfirmDialog(message)
    confirm_dialog = RoundedChoiceDialog(message)
    if confirm_dialog.exec_():
        LOGGER.info('user_choice: Yes')
        return True

    LOGGER.info('user_choice: No')
    return False


def get_user_confirm(message: str) -> bool:
    """
    Args:
        message: message string

    Returns:
        True if user accepts

    Raises:
        UserCancelledError: if user does not accept
    """
    # confirm_dialog = ConfirmDialog(message)
    confirm_dialog = RoundedConfirmDialog(message)
    if not confirm_dialog.exec_():
        raise UserCancelledError('Export cancelled by user.')
    return True


def get_file_path_from_user(pre_filled_file_path=None) -> Path:
    file_path_dialog = FilePathInputDialog(pre_filled_file_path)
    if file_path_dialog.exec_():
        file_path = file_path_dialog.path
        LOGGER.info(f'file_path: {file_path}')
        return file_path


def get_creation_mode_from_user(items, parent=None) -> Optional[Mode]:
    """
    Args:
        items:
        parent:

    Returns:
        Mode

    Raises:
        ValueError: if user cancels or closes the dialog.
    """
    new_dialog = CreationModeDialog(len(items), parent=parent)
    user_choice = new_dialog.exec_()
    LOGGER.info(f'user_choice: {user_choice}')
    if not user_choice:
        return None

    selected_option = Mode(user_choice)
    LOGGER.info(f'User selected: {selected_option.name}')
    return selected_option


def get_base_name_from_user(prefilled_name: str=None,
                            parent: QWidget=None) -> str:
    """
    Create a NameInputDialog instance to ask user a name input and
    returns it.
    Args:
        prefilled_name: prefilled name to put in the text line
        parent: optional parent widget for the Name Input Dialog

    Returns:
        name str

    Raises:
        RuntimeError: if user does not validate their input.
    """
    name_dialog = RiggingNameInputDialog(prefilled_name, parent=parent)
    if name_dialog.exec_():
        return name_dialog.textValue()
    raise UserCancelledError('Cancelled by user.')
