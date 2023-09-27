import pymel.core as pm
from smks_core.utils.maya.bounding_boxes import get_dimensions
from smks_core.utils.maya.attributes.add import add_attr


TARGET_ATTR = 'ws_target'


def add_world_space_leader(item):
    """
    Add a world space animated transform to parent given item
    :param item:
    :type item:
    :return:
    :rtype:
    """
    size = max(get_dimensions([item, ]))
    my_circle = pm.circle(radius=size, n=f'{item}_world_space_anim')[0]
    add_attr(my_circle, 'string', ln=TARGET_ATTR, dv=item)

    keyframes = pm.keyframe(item, query=True, timeChange=True)
    if not keyframes:
        matrix = pm.xform(item, q=True, ws=True, matrix=True)
        pm.xform(my_circle, ws=True, matrix=matrix)
    else:
        original_frame = pm.currentTime(query=True)
        for frame in keyframes:
            pm.currentTime(frame)
            pm.refresh()
            matrix = pm.xform(item, q=True, ws=True, matrix=True)
            pm.xform(my_circle, ws=True, matrix=matrix)

            for transform in 'trs':
                for axis in 'xyz':
                    pm.setKeyframe(my_circle, attribute=f'{transform}{axis}')
        pm.currentTime(original_frame)
    pm.parentConstraint(my_circle, item, mo=False)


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
