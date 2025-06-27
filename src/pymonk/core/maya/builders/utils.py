from typing import List, Optional

import pymel.core as pm
from pymel.core.nodetypes import Transform

from smks_core.src.exceptions import AttributeNameError
from smks_core.src.logging.singletons import LOGGER

from smks_core.src.maya.bounding_boxes import get_items_bounding_box

from smks_core.src.maya.nodes.attributes.add import add_attr
from smks_core.src.maya.nodes.attributes.duplicate import duplicate_attribute
from smks_core.src.maya.nodes.attributes.enums import ExtendedAttributeType
from smks_core.src.maya.nodes.attributes.utils import add_model_attribute

from smks_core.src.pymonk.core.exceptions.builders import MissingAnimError
from smks_core.src.pymonk.core.exceptions.limbs.guides import NoGuidesError

from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb


def get_limb_guides(limb: MayaLimb) -> Optional[List[Transform]]:
    try:
        source_guides = limb.get_guides_for_placement()
        if source_guides:
            return source_guides
        LOGGER.warning(f'Limb {limb} has no guides.')
        return None
    except NoGuidesError as e:
        LOGGER.warning(str(e))
        return None


def add_roundness_attr(blend_anim):
    """
    Add roundness attribute on switch_anim to activate the roundness
    feature on the elbow or knee.
    Args:
        blend_anim:

    Returns:
        self.switch_anim.roundness attribute (pm.nt.Attribute)
    """
    return add_model_attribute(f'{blend_anim}', LimbAttribute.ROUNDNESS)


def get_controls_from_degree(degree) -> int:
    """
    Return the amount of Control Vertices for each segment of the limb
    a segment if for instance: shoulder to elbow, elbow to wrist, hip to
    knee, knee to ankle.
    Args:
        degree (int): curve's degree (either 1, 2 or 3)

    Returns (int):
        amount of Control Vertices for each segment of the limb
    """
    if degree == 2:
        return 3
    elif degree == 3:
        return 4
    else:
        raise RuntimeError(f'Expected degree in (2, 3), got: {degree}')


def adjust_cube_ik_anim_shape(foot_ik_anim, guide_transforms):
    if not foot_ik_anim:
        raise MissingAnimError(f'Expected a foot_ik_anim, got: '
                               f'{foot_ik_anim}')
    guide_transforms.append(foot_ik_anim)
    bbox = [-1, -1, -1, 1, 1, 1]
    bbox = get_items_bounding_box(guide_transforms, include_shapes=False)
    minx, miny, minz, maxx, maxy, maxz = bbox
    coordinates = (
    ((5, 9), (minx, miny, maxz)), ((6, 14), (minx, miny, minz)),
    ((3, 15), (minx, maxy, minz)), ((0, 4), (minx, maxy, maxz)),

    ((8, 10), (maxx, miny, maxz)), ((7, 13), (maxx, miny, minz)),
    ((2, 12), (maxx, maxy, minz)), ((1, 11), (maxx, maxy, maxz)))
    for indexes, position in coordinates:
        vertices = [f'{foot_ik_anim}.cv[{i}]' for i in indexes]
        pm.xform(vertices, ws=True, t=position)


def connect_stretchy_parent_stretch_attribute(stretchy_parent: MayaLimb,
                                              ik_anims: List[Transform]):
    for ik_anim in ik_anims:
        add_attr(ik_anim, ExtendedAttributeType.SEPARATOR,
                 stretchy_parent.build_type)
    for attr_name in LimbAttribute.STRETCH_ATTRIBUTES:
        pymel_limb_attr = stretchy_parent.attribute.get(attr_name)

        ik_base_anim = ik_anims[0]
        if ik_base_anim is None:
            raise ValueError('ik_anim cannot be None.')
        assert pm.objExists(ik_base_anim), (f'Expecting an existing '
                                            f'ik_anim, got: {ik_base_anim}.')
        try:
            LOGGER.info(f'pymel_limb_attr: {pymel_limb_attr}')
            attr = duplicate_attribute(pymel_limb_attr, ik_base_anim)
        except AttributeNameError as e:
            attr = pm.PyNode(f'{ik_base_anim}.{attr_name}')
        stretchy_parent.elements.connect.connect_attr(attr, attr_name)
