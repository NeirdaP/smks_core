from typing import Union, Tuple, List

from maya import cmds

from smks_core.logging import LOGGER
from smks_core.maya.bounding_boxes import (get_items_bounding_box,
                                           get_dimensions_from_b_box,
                                           get_max_bounding_size)
from smks_core.maya.hierarchy import get_transforms_recursive


def copy_anim_xforms(original_anim: str, mirror_anim: str = None):
    original_matrix = cmds.xform(original_anim, q=True, ws=False, matrix=True)
    cmds.xform(mirror_anim, ws=False, matrix=original_matrix)


def mirror_center_anim(
        anim: str,
        mirror_t_vector: Union[Tuple[int], List[int]] = (-1, 1, 1),
        mirror_r_vector: Union[Tuple[int], List[int]] = (1, -1, -1)):
    """
    Args:
        anim:
        mirror_t_vector: vector to apply to translations (tuple)
        mirror_r_vector: vector to apply to rotations (tuple)
    """
    kwargs = {'objectSpace': True}
    for kwarg, vector in (('t', mirror_t_vector), ('ro', mirror_r_vector)):
        _kwargs = {kwarg: True}
        _kwargs.update(kwargs)
        value = cmds.xform(anim, q=True, **_kwargs)
        negative_value = [a * b for a, b in zip(value, vector)]
        _kwargs[kwarg] = negative_value
        cmds.xform(anim, **_kwargs)


def switch_anim_xforms(original_anim: str, mirror_anim: str=None):
    original_matrix = cmds.xform(original_anim, q=True, ws=False, matrix=True)
    mirror_matrix = cmds.xform(mirror_anim, q=True, ws=False, matrix=True)

    cmds.xform(original_anim, ws=False, matrix=mirror_matrix)
    cmds.xform(mirror_anim, ws=False, matrix=original_matrix)


def switch_anims_xforms(original_anims: List[str], mirror_anims: List[str]):
    anims_amount = len(original_anims)
    mirror_anims_amount = len(mirror_anims)
    if not mirror_anims_amount == anims_amount:
        raise ValueError(f'Expected the same amount of animation '
                         f'controllers on both sides, got: {anims_amount} '
                         f'original_anims and {mirror_anims_amount} '
                         f'mirror_anims.')
    for original, mirror in zip(original_anims, mirror_anims):
        switch_anim_xforms(original, mirror)

def flip_anim(
        anim, mirror_anim, mirror_t_vector=(-1, 1, 1),
        mirror_r_vector=(1, -1, -1)):
    if not mirror_anim:
        LOGGER.warning(f'{anim} has no mirror_anim and will be ignored.')
        return 0
    if anim == mirror_anim:
        mirror_center_anim(anim.name(),
                           mirror_t_vector=mirror_t_vector,
                           mirror_r_vector=mirror_r_vector)
        return 1
    else:
        switch_anim_xforms(anim, mirror_anim)
        return 1


def mirror_anim(
        anim, mirror_anim, mirror_t_vector=(-1, 1, 1),
        mirror_r_vector=(1, -1, -1)):
    if not mirror_anim:
        LOGGER.warning(f'{anim} has no mirror_anim and will be ignored.')
        return 0
    if anim == mirror_anim:
        # self.mirror_center_anim(anim, mirror_t_vector=mirror_t_vector,
        #                         mirror_r_vector=mirror_r_vector)
        return 0
    else:
        copy_anim_xforms(anim.name(), mirror_anim)
        return 1


def get_height_and_size_from_items(transforms) -> Tuple[float, float]:
    """
    Get the bounding box of given transform's center and return it's height,
    and bigget size
    Args:
        transforms:

    Returns:

    """
    items_recursive = get_transforms_recursive(tuple(transforms))
    bbox = get_items_bounding_box(tuple(items_recursive))
    dimensions = get_dimensions_from_b_box(tuple(bbox))
    height = bbox[4]  ## max Y
    ground_dimensions = dimensions[0], dimensions[2]
    size = get_max_bounding_size(ground_dimensions)
    return height, size
