"""Attributes."""
import logging
import pymel.core as pm
from smks_core.utils.maya import attributes
from smks_core.utils.maya import decorators
from smks_core.utils.maya import shapes
from smks_core.rigging import naming

DEFAULT_NAMING_CONVENTION = naming.DEFAULT_NAMING_CONVENTION


def add_scale_attributes(item, naming_convention=DEFAULT_NAMING_CONVENTION):
    """
    Add two custom attributes to drive the X,Y and Z Scale value of given item
    such as:
    ScaleX = global_scale_attr * lineup_size_attr
    ScaleY = global_scale_attr * lineup_size_attr
    ScaleZ = global_scale_attr * lineup_size_attr
    """
    logging.info('Adding scale attributes to {}'.format(item))
    global_scale_attr = attributes.add_attr(
        item, attr_type='double', ln='globalScale', min_value=0.001, dv=1.0)
    lineup_size_attr = attributes.add_attr(
        item, attr_type='double', ln='lineupSize', min_value=0.001, dv=1.0)

    global_lineup_mdl = pm.createNode(
        'multDoubleLinear', n=naming_convention.get_name(
            core_name='global_lineup', item_type='multDoubleLinear',
            side=None))

    pm.connectAttr(global_scale_attr, global_lineup_mdl.input1)
    pm.connectAttr(lineup_size_attr, global_lineup_mdl.input2)

    pm.connectAttr(global_lineup_mdl.output, item.scaleX)
    pm.connectAttr(global_lineup_mdl.output, item.scaleY)
    pm.connectAttr(global_lineup_mdl.output, item.scaleZ)
    pm.setAttr(item.scale, lock=True)


@decorators.undoable
def blend_attributes(leader_attr, follower_attr):
    """Connect follower_attr = 1 - leader_attr."""
    logging.info('follower_attr: {}'.format(follower_attr))
    logging.info('leader_attr: {}'.format(leader_attr))
    if not leader_attr:
        raise RuntimeError("leader_attr cannot be: '{}'".format(
            leader_attr))
    if not pm.objExists(leader_attr):
        raise RuntimeError("leader_attr: '{}' does not exist".format(
            leader_attr))

    if not follower_attr:
        raise RuntimeError("follower_attr cannot be: '{}'".format(
            follower_attr))
    if not pm.objExists(follower_attr):
        raise RuntimeError("follower_attr: '{}' does not exist".format(
            follower_attr))
    leader_attr = pm.Attribute(leader_attr)
    follower_attr = pm.Attribute(follower_attr)
    logging.info('follower_attr: {}'.format(follower_attr))
    logging.info('leader_attr: {}'.format(leader_attr))

    mult = pm.createNode('multDoubleLinear', n='mult')
    add = pm.createNode('addDoubleLinear', n='add')

    # mc.setAttr('.'.join([mult, 'input1']), -1)
    mult.input1.set(-1)
    pm.connectAttr(leader_attr, mult.input2)

    # mc.setAttr('.'.join([add, 'input1']), 1)
    add.input1.set(1)
    # mc.connectAttr('.'.join([mult, 'output']), '.'.join([add, 'input2']))
    pm.connectAttr(mult.output, add.input2)

    # mc.connectAttr('.'.join([add, 'output']), follower_attr)
    pm.connectAttr(add.output, follower_attr)


def get_inMesh_attr(item_transform):
    """
    Return item's inMesh attribute
    Raise an error if given item has more than one shape
    """
    source_shape = shapes.get_shape(item_transform)
    logging.info('source_shape: {} (type: {})'.format(
        source_shape, type(source_shape)))
    return source_shape.inMesh


def get_outMesh_attr(item_transform):
    """
    Return item's outMesh attribute
    Raise an error if given item has more than one shape
    """
    source_shape = shapes.get_shape(item_transform)
    return source_shape.outMesh


def check_connectable_meshs(source_msh, dest_msh):
    """
    Return True if dest_msh has no incoming connection in his shape's inMesh
    attribute and False otherwise
    Raise an Error if dest_msh has more than one shape
    """
    return attributes.check_connectable_attribute(get_inMesh_attr(dest_msh))


@decorators.undoable
def connect_meshes(source_msh, dest_msh):
    source_attr = get_outMesh_attr(source_msh)
    dest_attr = get_inMesh_attr(dest_msh)
    logging.debug('Connecting {} -> {}'.format(source_attr, dest_attr))
    pm.connectAttr(source_attr, dest_attr)
