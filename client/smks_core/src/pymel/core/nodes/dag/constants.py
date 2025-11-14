from smks_core.src.maya.rigging.smart_create import (
    Mode, get_ignore_selection_matrices, get_create_for_each_matrices)



# Local Relative Imports
from .xforms.utils import get_create_at_center_matrices

MODE_TO_MATRICES_FUNCTION = {
    Mode.IGNORE_SELECTION_MATRICES: get_ignore_selection_matrices,
    Mode.CREATE_AT_CENTER_MATRICES: get_create_at_center_matrices,
    Mode.CREATE_FOR_EACH_MATRICES: get_create_for_each_matrices,
    Mode.IGNORE_SELECTION_MATRICES.value: get_ignore_selection_matrices,
    Mode.CREATE_AT_CENTER_MATRICES.value: get_create_at_center_matrices,
    Mode.CREATE_FOR_EACH_MATRICES.value : get_create_for_each_matrices}
