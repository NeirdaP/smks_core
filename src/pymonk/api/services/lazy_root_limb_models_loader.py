from typing import List

from maya import cmds
from smks_core.src.pymonk.core.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.src.pymonk.core.maya.maya_limb_models.utils import (
    get_root_limb_models)


class LazyRootLimbModelsLoader:
    _instance = None  # Singleton instance

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._root_limb_models = []
        return cls._instance

    def __init__(self):
        if not hasattr(self, "_initialized"):  # Prevent re-initialization
            self._initialized = True  # Flag to prevent re-init

    # region Properties
    @property
    def ignore_referenced_roots(self):
        return True

    @property
    def root_limb_models(self) -> List[MayaLimbModel]:
        """
        Store limb_models in a class attribute.
        Returns:

        """
        if not self._root_limb_models:
            _root_limb_models = get_root_limb_models(
                    ignore_referenced=self.ignore_referenced_roots)
            self._remove_ghost_root_limb_models()
            self._root_limb_models.extend(lm for lm in _root_limb_models if
                                          lm not in self._root_limb_models)
        return self._root_limb_models
    # endregion

    # region Private Methods
    def _remove_ghost_root_limb_models(self):
        """Removes non-existent root limb models from the cache."""
        self._root_limb_models = [lm for lm in self._root_limb_models if
                                  cmds.objExists(str(lm))]
    # endregion
