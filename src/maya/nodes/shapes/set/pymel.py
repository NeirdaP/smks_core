from typing import List

from pymel import core as pm
from pymel.core.nodetypes import Shape

from smks_core.src.maya.nodes.shapes.colors.utils import set_color_index
from smks_core.src.maya.nodes.dag.create import scale_shapes


def _set_shape_color(ref_shape: Shape, i: int, color_indexes: List[int]):
    if i in range(len(color_indexes)):
        color_index = color_indexes[i]
    else:
        color_index = color_indexes[-1]
    set_color_index(f'{ref_shape}', color_index)


def _parent_shape(ref_shape, item):
    ref_shape = pm.parent(ref_shape, item, r=True, s=True)[0]
    return ref_shape


def _set_shape_scale(ref_shape, scale, allow_rescale=True):
    if allow_rescale:
        scale_shapes(ref_shape, scale=scale)


def _set_shape_nice_name(ref_shape, item):
    transform = item.split('|')[-1]
    nice_name = f'{transform}Shape'
    ref_shape = pm.rename(ref_shape, f'{nice_name}#')
    return ref_shape
