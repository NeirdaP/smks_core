from supa.lib.py_tools.base_mvc_pattern.model import BaseMVCModel


class PymonkModel(BaseMVCModel):
    """
    Meta Model that centralises all different models needed for the different
    Pymonk graph views.
    """

    def __init__(self):
        super().__init__()
        self._current_root_limb_model_index = 0  # used when multiple roots
        self.read_only = True  # Is the view read only? True for Pycoeur

    # region Properties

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