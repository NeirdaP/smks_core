# Standard Libraries
from pathlib import Path
from typing import Optional

from pymonk.src.core.maya.limb_type_tools import get_maya_limb_from_model
from pymonk.src.core.maya.maya_limb_models.utils import get_root_limb_models
from pymonk.src.core.maya.maya_limbs.maya_root_limb import MayaRootLimb
# Core
from smks_core.src.smks_utils.logging import LOGGER

# Core - Python
from smks_core.src.smks_utils.files import (write_json_file,
                                            get_ordered_dict_from_file)
from smks_core.src.smks_utils.python.ordered_dicts import (increment_key_index,
                                                           decrement_key_index)

# Pymonk
from pymonk.src.core.exceptions import PymonkException
from pymonk.src.core.maya.assets.maya_asset import MayaAsset


class HookConfigController:

    def __init__(self, view):
        self._view = view
        self._data = None
        self._limb = None

        self.file_path = Path(
            '/src/lib/py_tools/projects/JOBS/limb_to_props.json')

    @property
    def data(self):
        if self._data is None:
            self.load_data_from_file()
        return self._data

    @property
    def limbs(self):
        return list(self.data.keys())

    @property
    def asset(self) -> Optional[MayaAsset]:
        root_limb_models = get_root_limb_models(ignore_referenced=False)
        if len(root_limb_models) != 1:
            raise PymonkException(f'Expected exactly 1 root limb model, got: '
                                  f'{root_limb_models}.')
        root_limb = get_maya_limb_from_model(root_limb_models[0])
        assert isinstance(root_limb, MayaRootLimb)
        return MayaAsset(root_limb)

    @property
    def view(self):
        return self._view

    @property
    def limb(self) -> str:
        return self._limb

    def load_data_from_file(self):
        LOGGER.info(f'Getting data from file_path: {self.file_path}')
        self._data = get_ordered_dict_from_file(self.file_path)
        if self.data is None:
            raise RuntimeError('Missing data.')

    def save_data(self):
        LOGGER.info(f'Saving data to file_path: {self.file_path}')
        if self.data is None:
            raise RuntimeError('Missing data.')
        write_json_file(self.data, self.file_path)

    def set_selected_limb(self, limb: str):
        self._limb = limb

    def _select_limb(self, limb: str):
        index = self.limbs.index(limb)
        self.view.select_limb_index(index)

    def move_key_up(self):
        limb = self.limb
        self._data = increment_key_index(self.data, limb)
        self.view.update_limbs_widget()
        self._select_limb(limb)

    def move_key_down(self):
        limb = self.limb
        self._data = decrement_key_index(self.data, limb)
        self.view.update_limbs_widget()
        self._select_limb(limb)

    def run(self):
        self.view.set_controller(self)
        self.view.show()
