# Pymel
import pymel.core as pm
from pymel.api.plugins import Transform
from pymel.core.general import Attribute
from pymel.core.nodetypes import Constraint

# core - Utils
from smks_core.src.smks_utils.logging import LOGGER


TARGET_ATTR = 'ws_target'


def get_constraints(target: Transform,
                    constrained_attributes) -> list[Constraint]:
    """

    Args:
        target: item that receives a pairBlend connection
        constrained_attributes: list of attributes that may receive a
        constraint connection.

    Returns:
        list of constraints affecting target
    """
    pair_blends = list()
    for attribute in constrained_attributes:
        full_attribute = f'{target}.{attribute}'
        pair_blends.extend(pm.listConnections(full_attribute, type='pairBlend',
                                              s=True, d=False))
    pair_blends = set(pair_blends)
    print(f'Found {len(pair_blends)} pairBlend nodes: {pair_blends}.')

    constraints = []
    for pair_blend in pair_blends:
        found_constraints = pm.listConnections(pair_blend, type='constraint',
                                               s=True, d=False)
        for const in found_constraints:
            if const not in constraints:
                constraints.append(const)
    print(f'Found {len(constraints)} constraint nodes: {constraints}.')
    return constraints


def remove_world_space_leader(item):
    if not hasattr(item, TARGET_ATTR):
        raise RuntimeError('Please select the World Space controller.')
    print(f'item {item} has a {TARGET_ATTR} attribute')
    target = item.getAttr(TARGET_ATTR)
    print(f'    target: {target}')

    attributes = []
    for transform in 'trs':
        for axis in 'xyz':
            attribute = f'{transform}{axis}'
            attributes.append(attribute)

    keyframes = pm.keyframe(item, query=True, timeChange=True)
    if keyframes:
        original_frame = pm.currentTime(query=True)
        for frame in keyframes:
            pm.currentTime(frame)
            pm.refresh()

            for attribute in attributes:
                full_attribute = f'{item}.{attribute}'
                pm.setKeyframe(target, attribute=full_attribute)

        pm.currentTime(original_frame)
    else:
        for attribute in attributes:
            full_attribute = f'{item}.{attribute}'
            pm.setKeyframe(target, attribute=full_attribute)

    pm.delete(get_constraints(target, attributes), item)


def get_mirror_value(attr: Attribute):
    """
    Args:
        attr: attribute to get mirror value from

    Returns:
        numeric value to get the mirrored transformation from given attr.
    """
    LOGGER.info(f'Getting mirror value for attribute: {attr}')
    original_value = attr.get()
    LOGGER.info(f'original_value: {original_value}')

    mirrored_value = original_value * -1
    LOGGER.info(f'mirrored_value: {mirrored_value}')
    return mirrored_value
