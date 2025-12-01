from typing import List

from maya import cmds

from smks_core.src.maya.core.nodes.xforms.api.matrices import get_mirrored_matrix
from smks_core.src.maya.core.nodes.xforms.enums import MirrorMethod


def mirror_transform(transform, method: MirrorMethod) -> List[float]:
    """Mirror given transform"""
    initial_matrix = cmds.xform(transform, q=True, ws=True, matrix=True)
    mirrored_matrix = get_mirrored_matrix(initial_matrix, method=method)
    cmds.xform(transform, ws=True, m=mirrored_matrix)
    return mirrored_matrix
