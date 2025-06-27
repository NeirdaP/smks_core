from pathlib import Path

from smks_core.src.exceptions import NoRemapDictError
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.ui.dialogs import (get_existing_file_path_from_user,
                                           get_any_file_path_from_user)
from smks_core.src.pipe.directories import get_asset_data_directory
from smks_core.src.python.dicts import print_dict
from smks_core.src.python.json_tools import get_json_content, write_json_file

from smks_core.src.python.observer_pattern import connect_signals_to_slots

from smks_core.api.remap_dialog._dialog import RemapInfluencesDialog
from smks_core.api.remap_dialog._model import RemapModel


class RemapDialogController:
    def __init__(self, model: RemapModel, view: RemapInfluencesDialog):
        super().__init__()
        self._view = view
        self._model = model

        self._asset_data_directory = get_asset_data_directory()
        self._remap_dict_directory = Path(self.asset_data_directory,
                                          'remap_dict')

        signals_to_slots = {
            view.load_remap_dict_clicked: self._load_remap_dict,
            view.save_remap_dict_clicked: self._save_remap_dict,
        }
        connect_signals_to_slots(signals_to_slots)

    @property
    def missing_influences(self):
        return self._model.missing_influences

    @property
    def skin_joints(self):
        return self._model.candidates

    @property
    def remap_dict(self):
        return self._model.remap_dict

    @property
    def asset_data_directory(self):
        return self._asset_data_directory

    @property
    def remap_dict_directory(self):
        return self._remap_dict_directory

    def get_remap_dict_from_user(self) -> dict:
        """
        Display the RemapDialog for user to define a remap dict.
        Returns:
            remap_dict
        """
        LOGGER.info('Getting remap_dict from user...')
        self._view.update_missing_influences_widget(self.missing_influences,
                                                    self.skin_joints)
        LOGGER.info(f'opening view: {self._view}...')
        result = self._view.exec_()
        print(f'result: {result}')
        if result:
            print("User clicked Ok")  # Do something with the accepted state
            self._model.set_remap_dict(self._view.get_remap_dict())
            return self.remap_dict
        else:
            print("User clicked Cancel")  # Do something with the rejected state

    def _load_remap_dict(self):
        LOGGER.info('Loading remap dict...')
        # file_path = self._view.get_remap_dict_file_path_from_user()
        file_path = get_existing_file_path_from_user(
                starting_directory=self.remap_dict_directory)
        remap_dict = get_json_content(file_path)
        self._model.validate_remap_dict(remap_dict)
        self._view.update_missing_influences_widget(self.missing_influences,
                                                  self.skin_joints,
                                                  remap_dict)

    def _save_remap_dict(self):
        LOGGER.info('Saving remap dict...')
        # file_path = self._view.get_remap_dict_file_path_from_user()
        file_path = get_any_file_path_from_user(
                starting_directory=self.remap_dict_directory)
        if not self.remap_dict:
            raise NoRemapDictError('Expected remap_dict, got: '
                                   f'{self.remap_dict}')
        write_json_file(self.remap_dict, file_path)
