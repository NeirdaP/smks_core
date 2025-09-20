from typing import List

import pymel.core as pm
from pymel.core.nodetypes import Transform

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.animation import ANIM_CURVE_TYPES

from smks_core.src.maya.bounding_boxes import get_dimensions

from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.nodes.attributes.attribute_types import StringAttr
from smks_core.src.maya.nodes.attributes.get.pymel import get_node_attrs
from smks_core.src.maya.nodes.attributes.utils import add_model_attribute
from smks_core.src.maya.nodes.create import create_controller
from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import (
    ShapePreset)
from smks_core.src.maya.rigging.connections import get_incoming_connections


TARGET_ATTR = 'ws_target'


def add_world_space_leader(item):
    """
    Add a world space animated transform to parent given item
    Args:
        item:

    Returns:
        Newly created world space animated transform
    """
    size = max(get_dimensions([item, ]))
    # my_circle = pm.circle(radius=size, n=f'{item}_world_space_anim')[0]
    scale = [size, ] * 3
    world_controller = create_controller(f'{item}_world_space_anim',
                                         shape_preset=ShapePreset.AXES,
                                         scale=scale)
    # add_attr(world_controller, 'string', ln=TARGET_ATTR, dv=item)
    add_model_attribute(str(world_controller),
                        StringAttr(TARGET_ATTR, dv=item))

    keyframes = pm.keyframe(item, query=True, timeChange=True)
    if not keyframes:
        matrix = pm.xform(item, q=True, ws=True, matrix=True)
        pm.xform(world_controller, ws=True, matrix=matrix)
    else:
        original_frame = pm.currentTime(query=True)
        for frame in keyframes:
            pm.currentTime(frame)
            pm.refresh()
            matrix = pm.xform(item, q=True, ws=True, matrix=True)
            pm.xform(world_controller, ws=True, matrix=matrix)

            for transform in 'trs':
                for axis in 'xyz':
                    pm.setKeyframe(world_controller,
                                   attribute=f'{transform}{axis}')
        pm.currentTime(original_frame)
    pm.parentConstraint(world_controller, item, mo=False)


def get_constraints(target, constrained_attributes):
    """
    :param target: item that receives a pairBlend connection
    :type target: pm.nt.Transform
    :param constrained_attributes: list of attributes that may receive a
    constraint connection.
    :type constrained_attributes:
    :return: list of constraints affecting target
    :rtype: list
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


def get_mirror_value(attr):
    """

    :param attr: attribute to get mirror value from
    :type attr: pm.nt.Attribute
    :return: numeric value to get the mirrored transformation from given attr.
    """
    LOGGER.info(f'Getting mirror value for attribute: {attr}')
    original_value = attr.get()
    LOGGER.info(f'original_value: {original_value}')

    mirrored_value = original_value * -1
    LOGGER.info(f'mirrored_value: {mirrored_value}')
    return mirrored_value



def mirror_item_attrs(item: Transform,
                      attr_exceptions: List[str]=(),
                      type_exceptions: List[str]=('string',)):
    """
    Mirror item attributes' value for animation mirror pose
    Args:
        item: Item to mirror
        attr_exceptions: attribute name exceptions
        type_exceptions: attribute type exceptions

    Returns:

    """
    kwargs = {'short_names': True, 'unlocked': True}

    all_attrs = get_node_attrs(item, **kwargs)

    # List user attributes
    user_attributes = pm.listAttr(item, k=True, ud=True)

    mirrored = []
    skipped = []
    for i, attr in enumerate(all_attrs):
        try:
            full_attr = pm.PyNode(f'{item}.{attr}')
            if full_attr.type() in type_exceptions:
                raise TypeError(f'{attr} is of a type_exception '
                                f'({full_attr.type()}).')
            # check if attr is in attr_exceptions
            elif attr in attr_exceptions:
                raise AttributeError(f'{attr} is an attr_exception.')
            else:
                # get mirror value
                mirror_value = get_mirror_value(full_attr)

                for flag in ('lock',):
                    info = pm.getAttr(full_attr, **{flag: True})
                    if pm.getAttr(full_attr, **{flag: True}):
                        raise RuntimeError(f'{attr} is locked.')

                # connections = pm.listConnections(full_attr)
                connections = get_incoming_connections(full_attr)
                if connections:
                    for source_plug, dest_plug in connections:
                        source_type = source_plug.node().type()
                        if source_type not in ANIM_CURVE_TYPES:
                            raise RuntimeError(f'{attr} is connected to a node '
                                               f'of type {source_type}. Only '
                                               f'Animation Curve connections '
                                               f'are allowed.')

            LOGGER.info(f'Applying mirror value: {mirror_value} to attribute '
                        f'{full_attr}.')
            full_attr.set(mirror_value)
            pm.setKeyframe(item, attribute=attr, t=[pm.currentTime(), ] * 2)
            mirrored.append(attr)
        except Exception as e:
            LOGGER.warning(f"Skipping attr {attr} because: {e}")
            skipped.append(attr)


@undoable
def mirror_items_attrs(items, attr_exceptions=()):
    if not items:
        return 0
    items_amount = len(items)
    amount = 0

    for i, item in enumerate(items):
        if mirror_item_attrs(item, attr_exceptions=attr_exceptions):
            amount += 1
    message = '{}mirrored {}/{} item{}.'.format(
        'Successfully ' * (amount > 0),
        amount, items_amount, 's' * (items_amount > 1))
    LOGGER.info(message)
    return amount
