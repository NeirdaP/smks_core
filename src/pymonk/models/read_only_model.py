from smks_core.src.pymonk.models.pymonk_model import PymonkModel


class PymonkReadOnlyModel(PymonkModel):
    # region Properties
    @property
    def graph(self):
        return self._graph

    @property
    def pipe(self):
        return self._pipe

    @property
    def skin(self):
        return self._skin

    @property
    def auto_skin(self):
        return self._auto_skin

    @property
    def auto_backup(self):
        return self._auto_backup

    @property
    def read_only(self):
        return self._graph.read_only
    
    @property
    def auto_refresh(self) -> bool:
        """
        Set to True to automatically refresh the Graph view when tab changes.
        """
        return self._auto_refresh

    @property
    # @measure_elapsed_time
    def current_root_limb_model_index(self):
        """
        integer property stored through a private attribute in the PymonkModel.
        Returns:
            stored index for the current root limb models
        """
        return self._current_root_limb_model_index

    @property
    def constraint_msh_grp(self):
        return self._constraint_msh_grp

    @property
    def create_fly(self):
        return self._create_fly

    @property
    def create_cog(self):
        return self._create_cog

    @property
    def delete_memory_locs(self):
        return self._delete_memory_locs

    @property
    def delete_protected_groups(self):
        return self._delete_protected_groups

    @property
    def from_side(self):
        return self._from_side

    @property
    def ui_naming_convention_name(self):
        return self._ui_naming_convention_name

    @property
    def mirror_vector(self):
        return self._mirror_vector

    @property
    def selected_build_type(self):
        return self._selected_build_type
    # endregion
