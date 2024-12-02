from typing import List, Tuple

import pymel.core as pm
from pymel.core.nodetypes import Transform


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
