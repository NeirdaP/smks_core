from typing import List

from pymel import core as pm
from pymel.core.nodetypes import Transform

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pymonk.core.exceptions.builders import GuidesOrderError
from smks_core.src.pymonk.core.exceptions.limbs.guides import (
    GuidesMismatchError)
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)


def is_guide(item: Transform):
    LOGGER.info(f'Checking if item {item} is a guide...')
    try:
        attribute = f'{item}.{LimbAttribute.LIMB_PART_TYPE}'
        connections = set(pm.listConnections(attribute, p=True))
        return any([LimbAttribute.GUIDES in connection.attrName()
                    for connection in connections])
    except pm.MayaAttributeError:
        return False


def is_tip_guide(item: Transform) -> bool:
    """
    Check the source connections from the limb_part_label attribute and
    verify that it's plugged into a tip_guide attribute.
    Args:
        item: item to verify as a tip_guide.

    Returns: True if connected to a tip_guide attribute.
    """
    connections = pm.listConnections(item.limb_part_label, s=True, d=False,
                                     p=True)
    return connections[0].attrName() == LimbAttribute.TIP_GUIDE


def check_guides_amount(source_guides: List[Transform],
                        destination_guides: List[Transform]):
    """

    Args:
        source_guides:
        destination_guides:

    Raises:
        GuidesMismatchError: if the amount of source and destination
        guides are different.
    """
    source_guides_amount = len(source_guides)
    destination_guides_amount = len(destination_guides)
    if source_guides_amount != destination_guides_amount:
        raise GuidesMismatchError(
                f'source {source_guides_amount} and destination '
                f'{destination_guides_amount} guides do not have the same '
                f'amount.')


def check_guides_order(source_guides: List[Transform],
                        destination_guides: List[Transform]):
    """
    TODO - Make this more reliable depending on the NamingConvention.
    Args:
        source_guides:
        destination_guides:

    Raises:
        GuidesOrderError: if source and destination guide names do not
        match. First character is ignored, assuming it contains the side.

    """
    for s, d in zip(source_guides, destination_guides):
        if s[1:] != d[1:]:
            raise GuidesOrderError(f'Expected matching guide, got source: '
                                   f'{s} and destination: {d}')
