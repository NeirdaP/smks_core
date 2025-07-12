from smks_core.src.maya.maths.constants import MIRROR_VECTOR
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION_NAME)
from smks_core.src.linguistics.naming_conventions.sides import SideName
from smks_core.src.python.maths.vectors.data_formats import Vector3
from smks_core.src.pymonk.models._graph import PymonkGraphModel
from smks_core.src.pymonk.models._pipe import PymonkPipeModel
from supa.lib.py_tools.features.skinning_panel.skin_view_model import (
    SkinViewModel)


class PymonkModel:
    """
    Meta Model that centralises all different models needed for the different
    Pymonk graph views.
    """

    def __init__(self):
        super().__init__()
        self._graph = PymonkGraphModel()
        self._pipe = PymonkPipeModel()
        self._skin = SkinViewModel()

        # Pymonk
        self._ui_naming_convention_name: str = DEFAULT_NAMING_CONVENTION_NAME

        # check boxes
        self._ignore_referenced_roots = True
        self._constrain_msh_grp: bool = True
        self._auto_refresh: bool = True

        # Set to True to automatically re-apply skin weights on geometries
        # members of the all_skin set.
        self._auto_skin: bool = True
        self._auto_backup: bool = True

        self._create_fly: bool = False
        self._create_cog: bool = False
        self._memory_locs: bool = False
        self._protected_groups: bool = True
        self._delete_protected_groups: bool = False
        self._delete_memory_locs: bool = False
        self._refresh = True  # Deprecated (used when changing tabs)

        # vectors
        self._mirror_vector: Vector3 = MIRROR_VECTOR

        self._from_side: SideName = SideName.LEFT  # mirror from this side

        self._selected_build_type: str = None

        # self._positions_to_update = []  # Deprecated
        # self._sizes_to_update = []  # Deprecated

        # Pycoeur
        self._current_root_limb_model_index = 0  # used when multiple roots
