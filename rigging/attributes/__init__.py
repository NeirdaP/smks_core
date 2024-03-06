"""Attributes."""
import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.exceptions import AttributeNameError

from smks_core.utils.python import list_tools

from smks_core.utils.maya.attributes.add import add_attr
from smks_core.utils.maya import attributes
from smks_core.utils.maya.attributes import connections, get_item_attrs
from smks_core.utils.maya import decorators
from smks_core.utils.maya import shapes

from smks_core.rigging import naming
from smks_core.rigging import connections as rig_connections
from smks_core.utils.python.list_tools import (get_alt_items,
                                               get_mismatching_items,
                                               get_matching_items, )

DEFAULT_NAMING_CONVENTION = naming.DEFAULT_NAMING_CONVENTION


def add_scale_attributes(item, use_existing_attributes=False,
                         naming_convention=DEFAULT_NAMING_CONVENTION):
    """
    Add two custom attributes to drive the X,Y and Z Scale value of given item
    such as:
    ScaleX = global_scale_attr * lineup_size_attr
    ScaleY = global_scale_attr * lineup_size_attr
    ScaleZ = global_scale_attr * lineup_size_attr
    """
    global_scale_attr_name = 'globalScale'
    lineup_size_attr_name = 'lineupSize'
    try:
        global_scale_attr = add_attr(item, attr_type='double',
                                     ln=global_scale_attr_name,
                                     min_value=0.001, dv=1.0)
    except AttributeNameError as e:
        if use_existing_attributes:
            global_scale_attr = pm.Attribute(f'{item}.{global_scale_attr_name}')
        else:
            raise e
    try:
        lineup_size_attr = add_attr(item, attr_type='double',
                                    ln=lineup_size_attr_name,
                                    min_value=0.001, dv=1.0)
    except AttributeNameError as e:
        if use_existing_attributes:
            lineup_size_attr = pm.Attribute(f'{item}.{lineup_size_attr_name}')
        else:
            raise e

    name = naming_convention.get_name(core_name='global_lineup',
                                      item_type='multDoubleLinear', side=None)
    global_lineup_mdl = pm.createNode('multDoubleLinear', n=name)

    pm.connectAttr(global_scale_attr, global_lineup_mdl.input1)
    pm.connectAttr(lineup_size_attr, global_lineup_mdl.input2)

    pm.setAttr(item.scale, lock=False)
    pm.connectAttr(global_lineup_mdl.output, item.scaleX)
    pm.connectAttr(global_lineup_mdl.output, item.scaleY)
    pm.connectAttr(global_lineup_mdl.output, item.scaleZ)
    pm.setAttr(item.scale, lock=True)
    lineup_size_attr.set(lock=True)


# @decorators.undoable
# def blend_attributes(leader_attr, follower_attr):
#     """
#     DEPRECATED - Use reverse_attribute instead
#     Connect follower_attr = 1 - leader_attr.
#     """
#     LOGGER.info('follower_attr: {}'.format(follower_attr))
#     LOGGER.info('leader_attr: {}'.format(leader_attr))
#     if not leader_attr:
#         raise RuntimeError("leader_attr cannot be: '{}'".format(
#             leader_attr))
#     if not pm.objExists(leader_attr):
#         raise RuntimeError("leader_attr: '{}' does not exist".format(
#             leader_attr))

#     if not follower_attr:
#         raise RuntimeError("follower_attr cannot be: '{}'".format(
#             follower_attr))
#     if not pm.objExists(follower_attr):
#         raise RuntimeError("follower_attr: '{}' does not exist".format(
#             follower_attr))
#     leader_attr = pm.Attribute(leader_attr)
#     follower_attr = pm.Attribute(follower_attr)
#     LOGGER.info('follower_attr: {}'.format(follower_attr))
#     LOGGER.info('leader_attr: {}'.format(leader_attr))

#     mult = pm.createNode('multDoubleLinear', n='mult')
#     add = pm.createNode('addDoubleLinear', n='add')

#     # mc.setAttr('.'.join([mult, 'input1']), -1)
#     mult.input1.set(-1)
#     pm.connectAttr(leader_attr, mult.input2)

#     # mc.setAttr('.'.join([add, 'input1']), 1)
#     add.input1.set(1)
#     # mc.connectAttr('.'.join([mult, 'output']), '.'.join([add, 'input2']))
#     pm.connectAttr(mult.output, add.input2)

#     # mc.connectAttr('.'.join([add, 'output']), follower_attr)
#     pm.connectAttr(add.output, follower_attr)


@decorators.undoable
def reverse_attributes(
        leader_attr, follower_attr,
        naming_convention=DEFAULT_NAMING_CONVENTION):
    """
    Link attribute1 to follower_attr.

    such as:
        follower_attr = 1-attribute1.
    """
    for input_attribute in (leader_attr, follower_attr):
        if not pm.objExists(input_attribute):
            raise AttributeError("Given attribute ({}) does not exist".format(
                input_attribute))

    node_name = leader_attr.nodeName()
    attr_name = leader_attr.attrName()

    side = naming.convention.get_side(node_name)

    reverse = pm.createNode('reverse', name=naming_convention.get_name(
        attr_name, item_type='reverse', side=side))

    pm.connectAttr(leader_attr, reverse.inputX)
    pm.connectAttr(reverse.outputX, follower_attr)


def check_connectable_meshs(source_msh, dest_msh):
    """
    Return True if dest_msh has no incoming connection in his shape's inMesh
    attribute and False otherwise
    Raise an Error if dest_msh has more than one shape
    """
    source_shape = shapes.get_shape(source_msh)
    return connections.check_connectable_attribute(attributes.get_inMesh_attr(
        source_shape))


def shadow_connect_attr(source_attr, dest_attr, force=False):
    """
    Set dest_attr's value with source_attr's value without connecting them.
    """
    value = pm.getAttr(source_attr)
    locked = pm.getAttr(dest_attr, lock=True)
    if locked and force:
        if force:
            pm.setAttr(dest_attr, lock=False)
            pm.setAttr(dest_attr, value)
            pm.setAttr(dest_attr, lock=True)
    if not locked:
        pm.setAttr(dest_attr, value)


def treat_attributes(source_attrs, dest_attrs, action, force=False):
    """
    Treat Attribute by applying on of the specified following actions.

    Actions:
        - connect
        - update
        - disconnect
    """
    assert source_attrs, "sources_attrs is empty."
    assert dest_attrs, "dest_attrs is empty."

    for source_attr, dest_attr in zip(source_attrs, dest_attrs):
        if pm.objExists(source_attr) and pm.objExists(dest_attr):
            if action == 'connect':
                rig_connections.connect_attribute(source_attr, dest_attr)
            elif action == 'update':
                shadow_connect_attr(source_attr, dest_attr, force=force)
            elif action == 'disconnect':
                rig_connections.disconnect_attr(source_attr, dest_attr)
            else:
                raise RuntimeError(f'Unrecognized action \'{action}\'.')


def connect_attributes(source_attrs, dest_attrs, force=False):
    """Connect attributes."""
    treat_attributes(source_attrs, dest_attrs, 'connect', force=force)


def update_attributes(source_attrs, dest_attrs):
    """Update attributes."""
    treat_attributes(source_attrs, dest_attrs, 'update')


#  __                       __          ___ ___  __     __       ___  ___  __
# /__` |  |\/| | |     /\  |__)     /\   |   |  |__) | |__) |  |  |  |__  /__`
# .__/ |  |  | | |___ /~~\ |  \    /~~\  |   |  |  \ | |__) \__/  |  |___ .__/
def treat_similar_attributes(
        source_item,
        destination_item,
        action,
        search=(''),
        replace=('')):
    """Treat similar attributes."""

    # source_attributes
    source_attributes = get_item_attrs(source_item,
                                       ignore_parents_for_multi=True)
    destination_attributes = get_item_attrs(destination_item)

    # matching_attributes
    matching_attributes = get_matching_items(source_attributes,
                                             destination_attributes)

    # mismatching_attributes
    zipped_mismatch_attrs = get_mismatching_items(
        source_attributes, destination_attributes)
    mismatching_attributes1, missmatching_attributes2 = zipped_mismatch_attrs

    source_attributes = list(matching_attributes)
    destination_attributes = list(matching_attributes)

    if mismatching_attributes1 and missmatching_attributes2:
        # alt_attributes
        alt_attributes1, alt_attributes2 = get_alt_items(
            mismatching_attributes1,
            missmatching_attributes2,
            search,
            replace
        )
        source_attributes.extend(alt_attributes1)
        destination_attributes.extend(alt_attributes2)

    src_length = len(source_attributes)
    dest_length = len(destination_attributes)
    assert src_length == dest_length, (f"source_attributes ({src_length}) and "
                                       f"destination_attributes "
                                       f"({dest_length}) have different "
                                       f"lengths")

    if action == 'connect':
        # connect_attributes
        connect_attributes(
            [source_item + '.' + attr for attr in source_attributes],
            [destination_item + '.' + attr for attr in destination_attributes]
        )
    elif action == 'update':
        update_attributes(
            [source_item + '.' + attr for attr in source_attributes],
            [destination_item + '.' + attr for attr in destination_attributes]
        )


def update_similar_attributes(
        source_item,
        destination_item,
        search=(''),
        replace=('')):
    """Update similar attributes."""
    treat_similar_attributes(
        source_item,
        destination_item,
        'update',
        search=search,
        replace=replace)


def connect_similar_attributes(
        source_item,
        destination_item,
        search=(''),
        replace=('')):
    """Connect similar attributes."""
    treat_similar_attributes(
        source_item,
        destination_item,
        'connect',
        search=search,
        replace=replace)


def create_global_scale_null(pos_anim='position_anim', sys_grp='system_grp'):
    gs_null = pm.group(em=True, p=sys_grp, n='global_scale_null')
    pm.scaleConstraint(pos_anim, gs_null)
    return gs_null
