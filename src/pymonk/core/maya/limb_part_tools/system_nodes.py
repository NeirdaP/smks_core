from typing import List

from pymel.core.nodetypes import Transform

from smks_core.src.pymonk.core.exceptions.builders import BuilderError
from smks_core.src.pymonk.core.maya.limb_hierarchy_tools import get_parent_limb
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb


def get_parent_ik_handle_nulls(limb: MayaLimb,
                               recursive: bool=None) -> List[Transform]:
    """
    Recursively return a list of ik_handle_nulls from given pymel_limbs,
    up to every parent that has at least one. Recursion stops at the
    first limbs that has none.
    Args:
        limb:
        recursive: Defaults to True.

    Returns:
        list of ik_handles for given PymelLimb of its parents, if any
    """
    if recursive is None:
        recursive = True

    ik_handle_nulls = []
    ik_handle_null = limb.ik_handle_null
    if not ik_handle_null:
        return ik_handle_nulls
    ik_handle_nulls.append(ik_handle_null)

    parent = get_parent_limb(limb)
    if parent and recursive:
        parent_ik_handle_nulls = get_parent_ik_handle_nulls(parent, recursive)
        ik_handle_nulls.extend(parent_ik_handle_nulls)
    return ik_handle_nulls


def get_parent_last_ik_root_null(limb: MayaLimb,
                                 recursive: bool=None) -> List[Transform]:
    """
    Recursively return a list of ik root nulls, starting from given
    limb, all the way up to the root of the hierarchy. Recursion
    stops at the first limbs that has none.
    Args:
        limb
        recursive: defaults to True.

    Returns:
        list of last ik root nulls
    """
    if recursive is None:
        recursive = True
    ik_root_null = limb.ik_root_null
    if not ik_root_null:
        return []

    parent = get_parent_limb(limb)
    ik_root_nulls = [ik_root_null, ]
    if parent:
        parent_ik_root_nulls = get_parent_last_ik_root_null(parent, recursive)
        if parent_ik_root_nulls:
            ik_root_nulls.extend(parent_ik_root_nulls)
    return ik_root_nulls


def get_ik_offset_null(limb: MayaLimb, recursive: bool=None) -> Transform:
    """
    Recursively return the first ik_offset null found from given
    pymel_limbs, up to every parent.
    Args:
        limb:
        recursive: defaults to True.

    Returns:
        List of ik_handles for given PymelLimb of its parents, if any.
    """
    if recursive is None:
        recursive = True
    ik_offset_null = limb.ik_offset_null
    if limb.is_root and not ik_offset_null:
        raise BuilderError('Reached the root without finding any '
                           'ik_offset_null.')
    if ik_offset_null:
        return ik_offset_null
    if recursive:
        parent = get_parent_limb(limb)
        return get_ik_offset_null(parent, recursive)


def get_parent_last_ik_offset_null(limb: MayaLimb,
                                   recursive=None) -> Transform:
    """
    Recursively return a list of ik controllers, starting from given
    pymel_limbs, all the way up to the root of the hierarchy. Recursion
    stops at the first limbs that has none.
    Args:
        limb:
        recursive: defaults to True.

    Returns:
        List of last ik root nulls.

    """
    if recursive is None:
        recursive = True

    ik_offset_null = limb.ik_offset_null
    if not ik_offset_null:
        return ik_offset_null
    ik_offset_nulls = [ik_offset_null, ]

    parent = get_parent_limb(limb)
    if parent and recursive:
        parent_ik_offset_nulls = get_parent_last_ik_offset_null(parent,
                                                                recursive)
        if parent_ik_offset_nulls:
            ik_offset_nulls.extend(parent_ik_offset_nulls)
    return ik_offset_nulls
