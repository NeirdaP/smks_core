from typing import Optional, Union

import pymel.core as pm
from pymel.core import Attribute
from pymel.core.nodetypes import Transform

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.dag.shapes.get.cmds import has_nurbs_shape
from smks_core.src.maya.nodes.xforms.enums import MayaXform
from smks_core.src.maya.rigging.constraint_switches import WORLD_PARENT
from smks_core.src.pymonk.core.enums.pymonk_enum import PymonkEnum
from smks_core.src.pymonk.core.maya.limb_type_tools import (
    get_maya_limb_of_build_type)

from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.pymonk.core.maya.limb_hierarchy_tools import (
    get_parent_limb, get_children_limbs)

from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb


def get_anim_recursive(limb: MayaLimb):
    anims = limb.anims
    children = get_children_limbs(limb)
    for child in children:
        anims.extend(get_anim_recursive(child))
    return anims


def get_ik_leader_recursive(limb) -> MayaLimb:
    """
    Recursively seek, bottom up, and return the top ik chain leader limbs
    or ik attribute which is identified as the first MayaLimbModel with a
    True, add_ik attribute value, and a parent with a False add_ik
    attribute value.
    Args:
        limb: ExtendedMayaLimb instance.

    Returns:
        top ik chain leader limbs or ik attribute.

    """
    parent_limb = get_parent_limb(limb)
    if not parent_limb.add_ik and limb.add_ik:
        return limb
    else:
        return get_ik_leader_recursive(parent_limb)


def get_selected_anim_controllers(recursive: bool=True):
    xforms = pm.ls('*_anim', type=MayaXform.TRANSFORM.value,
                   recursive=recursive)
    LOGGER.info(f'Found {len(xforms)} transforms_ending_with_anim.')
    anim_controllers = [_ for _ in xforms if has_nurbs_shape(f'{_}')]
    LOGGER.info(f'Found {len(anim_controllers)} anim_controllers.')
    return anim_controllers


def get_switch_anim_recursive(limb: MayaLimb,
                              return_limb: bool=False) -> Optional[Transform]:
    """

    Args:
        limb:
        return_limb: set to True if you want to return the first
        pymel_limbs with a switch_anim instead of the switch_anim itself.

    Returns:
        item connected into given pymel_limbs's switch_anim,
        or recursively returns parent limbs' switch_anim.
    """
    switch_anim = limb.get_single(LimbAttribute.SWITCH_ANIM)
    # switch_anim = self.switch_anim  # TODO - change inheritance order?

    if limb.is_root:
        assert not switch_anim
        return None
    if switch_anim:
        return limb if return_limb else switch_anim
    parent = get_parent_limb(limb)
    return get_switch_anim_recursive(parent, return_limb=return_limb)


def get_fingers_anim(limb: MayaLimb, recursive=True):
    fingers_anim = limb.fingers_anim
    if fingers_anim:
        return fingers_anim

    parent = get_parent_limb(limb)
    if parent:
        return get_fingers_anim(parent, recursive=recursive)
    return None


def get_best_fk_anim_parent(limb) -> Transform:
    """
    Returns:
        children_anim_anchor null if any, or the last fk controller.
    """
    children_anim_anchor = limb.children_anim_anchor
    if children_anim_anchor:
        return children_anim_anchor
    return limb.fk_anims[-1]


def get_parent_last_ik_anims(limb: MayaLimb, recursive=None) -> list:
    """
    Recursively return a list of ik controllers, starting from given
    pymel_limbs, all the way up to the root of the hierarchy. Recursion
    stops at the first limbs that has none.
    Args:
        limb
        recursive: defaults to True

    Returns:
        list of last ik controllers
    """
    if recursive is None:
        recursive = True

    ik_anims = limb.ik_anims
    if not ik_anims:
        return ik_anims
    recursive_ik_anims = [limb.ik_anims[-1], ]

    parent = get_parent_limb(limb)
    if parent and recursive:
        parent_ik_anims = get_parent_last_ik_anims(parent, recursive)
        if parent_ik_anims:
            recursive_ik_anims.extend(parent_ik_anims)
    return recursive_ik_anims


def recursive_get_space_switch_leaders(limb: MayaLimb,
                                       exceptions=None) -> Union[list, tuple]:
    """
    Returns all the elements we need for a constraint switch (parent
    controllers + World) through a recursive method.
    Args:
        limb:
        exceptions:

    Returns:
        List of leaders
    """
    if exceptions is None:
        exceptions = (PymonkEnum.HIP, PymonkEnum.LEG,
                      PymonkEnum.CLAVICLE, PymonkEnum.ARM)

    if limb.is_root:
        leaders_list = limb.fk_anims
        leaders_list.reverse()
        leaders_list.append(WORLD_PARENT)
        return leaders_list
    else:
        leaders_list = list()
        if limb.type not in exceptions:
            leaders_list.append(limb.fk_anims[-1])
        parent = get_parent_limb(limb)
        leaders_list.extend(recursive_get_space_switch_leaders(
                parent, exceptions=exceptions))
    return leaders_list


def get_leader_ik_attr_recursive(
        limb: MayaLimb, return_limb: bool = None) \
        -> Union[Attribute, MayaLimb]:
    """
    Recursively seek, bottom up, and return the top ik chain leader limbs
    or ik attribute which is identified as the first PymelLimb with a True,
    add_ik attribute value, and a parent with a False add_ik attribute
    value.
    Args:
        limb: limb to look from.
        return_limb: set to True if you want to return the MayaLimb itself.

    Returns:
        leader ik attribute, or MayaLimb holding the leader ik attribute.
    """
    parent = get_parent_limb(limb)
    if not parent.add_ik and limb.add_ik:
        return limb if return_limb else limb.add_ik_attr
    else:
        return get_leader_ik_attr_recursive(parent,
                                                return_limb=return_limb)


def get_eyes_anim():
    eyes_limb = get_maya_limb_of_build_type(PymonkEnum.EYES)
    eyes_anims = eyes_limb.fk_anims
    assert len(eyes_anims) == 1, (f'Expected exactly 1 eyes_anim, got: '
                                  f'{eyes_anims}')
    return eyes_limb.fk_anims[0]
