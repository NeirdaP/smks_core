from typing import List

from pymel.core.nodetypes import Transform

from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.python.object_types import check_types


def add_limb_geometries(limb: MayaLimb, geometries):
    """
    Connect the given transform nodes to the LIMB_GEOMETRIES multi attribute
    of the models. Note: Used with TeethRigBuilder.
    """
    check_types(geometries, Transform, 'geometries')
    for geo in geometries:
        limb.elements.connect.multi(geo, LimbAttribute.LIMB_GEOMETRIES)


def remove_limb_geometries(limb: MayaLimb) -> List[str]:
    geometries = limb.elements.get_multi(LimbAttribute.LIMB_GEOMETRIES)
    limb.attribute.reset_multi_attr(LimbAttribute.LIMB_GEOMETRIES)
    return [str(_) for _ in geometries]
