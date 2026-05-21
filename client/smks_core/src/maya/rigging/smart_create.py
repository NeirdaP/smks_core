from enum import Enum

from maya import cmds


from smks_core.src.maya.core.nodes.dag.constants import MAYA_IDENTITY
from smks_core.src.maya.core.nodes.dag.transforms.utils import (
    get_world_position)
from smks_core.src.maya.core.maths_utils import get_matrix_from_position

DEFAULT_MATRICES = [list(MAYA_IDENTITY), ]


def get_ignore_selection_matrices(selected_items):
    """
    Return single matrix at the world's identity
    :param selected_items:
    :type selected_items:
    :return:
    :rtype:
    """
    return list(DEFAULT_MATRICES)


def get_create_for_each_matrices(selected_items):
    flatten_selected_items = cmds.ls(selected_items, flatten=True)
    matrices = []
    for item in flatten_selected_items:
        matrix = get_matrix_from_position(get_world_position(item))
        matrices.append(matrix)
    return matrices


class Mode(Enum):
    IGNORE_SELECTION_MATRICES = 1
    CREATE_AT_CENTER_MATRICES = 2
    CREATE_FOR_EACH_MATRICES = 3


