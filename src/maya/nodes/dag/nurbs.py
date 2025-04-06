from typing import List, Tuple

import pymel.core as pm
from pymel import core as pm
from pymel.core.nodetypes import Transform

from smks_core.src.maya.nodes.xforms.cmds import update_matrix_position
from smks_core.src.maya.nodes.xforms.constants import MAYA_IDENTITY


def create_width_curves(split_amount: int, length: float, width: float,
                        base_name:str, aim_vector: Tuple[float, float, float],
                        parent: Transform) -> List[Transform]:
    step = length / (split_amount - 1)
    curves = []
    for i in range(split_amount):
        offset = -length * .5 + (step * i)
        curve = pm.curve(d=1,
                         p=[(0, 0, width * .5), (0, 0, -width * .5)],
                         k=[0, 1], name=f'{base_name}_{i}_build_crv')
        position = [a * offset for a in aim_vector]
        pm.xform(curve, ws=True, t=position)
        curves.append(curve)

    pm.parent(curves, parent)
    return curves


def get_cv_matrices_from_curve_cvs(curve, ref_joint=None):
    """
    Get the position of every control vertex
    Args:
        curve (pm.nt.Transform, pm.nt.NurbsCurve):
        ref_joint (pm.nt.Joint):

    Returns (list): list of matrices
    """
    cvs_positions = curve.getCVs(space='world')

    if ref_joint:
        assert isinstance(ref_joint, pm.nt.Joint), (
            f'Expected a joint of type pm.nt.Joint, got: {ref_joint} of '
            f'type {type(ref_joint)}')
        origin_matrix = pm.xform(ref_joint, q=True, ws=True, matrix=True)
    else:
        origin_matrix = MAYA_IDENTITY

    matrices = []
    for cv_position in cvs_positions:
        matrix = update_matrix_position(origin_matrix, cv_position)
        matrices.append(matrix)

    return matrices
