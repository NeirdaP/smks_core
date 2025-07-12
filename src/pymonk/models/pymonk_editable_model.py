from smks_core.src.logging.singletons import LOGGER
from smks_core.src.linguistics.naming_conventions.sides import MIRROR_SIDES
from smks_core.src.python.maths.vectors.data_formats import Vector3
from smks_core.src.python.object_types import check_type

from smks_core.src.pymonk.models.read_only_model import (
    PymonkReadOnlyModel)


class PymonkEditableModel(PymonkReadOnlyModel):

    # region Public Methods
    def set_root_limb_model_index(self, index: int):
        check_type(index, int, 'index')
        self._current_root_limb_model_index = index
        LOGGER.info(f'self.current_root_limb_index: {index}')

    def set_constrain_msh_grp(self, state: bool):
        check_type(state, bool, 'state')
        self._constrain_msh_grp = state
        LOGGER.info(f'self.constrain_msh_grp: {self.constrain_msh_grp}')

    def set_create_fly(self, state: bool):
        check_type(state, bool, 'state')
        self._create_fly = state
        LOGGER.info(f'self.create_fly: {self.create_fly}')

    def set_create_cog(self, state: bool):
        check_type(state, bool, 'state')
        self._create_cog = state
        LOGGER.info(f'self.create_cog: {self.create_cog}')

    def set_delete_memory_locs(self, state: bool):
        check_type(state, bool, 'state')
        self._delete_memory_locs = state

    def set_delete_protected_groups(self, state: bool):
        check_type(state, bool, 'state')
        self._delete_protected_groups = state

    def set_from_side(self, side):
        if not side in MIRROR_SIDES:
            raise ValueError(f'Expected a side from {MIRROR_SIDES}, got: '
                             f'{side}')
        self._from_side = side

    def set_ui_naming_convention_name(self, naming_convention_name: str):
        check_type(naming_convention_name, str, 'naming_convention_name')
        self._ui_naming_convention_name = naming_convention_name

    def set_mirror_vector(self, mirror_vector: Vector3):
        check_type(mirror_vector, Vector3, 'mirror_vector')
        self._mirror_vector = mirror_vector

    def set_auto_skin(self, state: bool):
        """
        Args:
            state: Set to True to automatically re-apply skin weights on
            geometries members of the all_skin set.
        """
        check_type(state, bool, 'state')
        self._auto_skin = state

    def set_auto_backup_skin_weights(self, state: bool):
        check_type(state, bool, 'state')
        self._auto_backup = state
        LOGGER.info(f'self._auto_backup: {self._auto_backup}')

    def set_selected_build_type(self, build_type: str):
        check_type(build_type, str)
        self._selected_build_type = build_type
    # endregion
