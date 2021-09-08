"""Attributes."""
import logging
import pymel.core as pm
from smks_core.utils.maya import attributes
from smks_core.utils.maya import decorators
from smks_core.utils.maya.exceptions import NoShapeError
from smks_core.utils.maya import pymel_tools
from smks_core.utils.maya import shapes
from smks_core.rigging import naming

SPACE = ' ' * 4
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


# @decorators.undoable
# def blend_attributes(leader_attr, follower_attr):
#     """
#     DEPRECATED - Use reverse_attribute instead
#     Connect follower_attr = 1 - leader_attr.
#     """
#     logging.info('follower_attr: {}'.format(follower_attr))
#     logging.info('leader_attr: {}'.format(leader_attr))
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
#     logging.info('follower_attr: {}'.format(follower_attr))
#     logging.info('leader_attr: {}'.format(leader_attr))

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
    item_transform = pymel_tools.get_pymel_item(item_transform)
    try:
        source_shape = shapes.get_shape(item_transform)
        return source_shape.outMesh
    except Exception:
        raise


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


def get_outcoming_connections(node):
    """
    :return: list of tuples of each connected couple (source, dest)
    :rtype: list
    """
    outcoming_connections = pm.listConnections(node, p=True, s=False, d=True)
    connection_table = []
    for start_plug in outcoming_connections:
        # Reading where connectio ends
        end_plug = pm.listConnections(start_plug, p=True, s=True, d=False)[0]
        start_plug = attributes.get_alias_attr(start_plug)
        end_plug = attributes.get_alias_attr(end_plug)
        connection_table.append((start_plug, end_plug))
    logging.info('outcoming_connections:')
    for start, end in connection_table:
        logging.info('{}- {} ({}) -> {} ({})'.format(
            SPACE, start, type(start), end, type(end)))
    return connection_table
    return connection_table


def get_incoming_connections(node):
    """
    :return: list of tuples of each connected couple (source, dest)
    :rtype: list
    """
    incoming_connections = pm.listConnections(node, p=True, s=True, d=False)
    connection_table = []
    for end_plug in incoming_connections:
        # Reading where connectio ends
        start_plug = pm.listConnections(end_plug, p=True, s=False, d=True)[0]
        start_plug = attributes.get_alias_attr(start_plug)
        end_plug = attributes.get_alias_attr(end_plug)
        connection_table.append((start_plug, end_plug))

    logging.info('incoming_connections:')
    for start, end in connection_table:
        logging.info('{}- {} ({}) -> {} ({})'.format(
            SPACE, start, type(start), end, type(end)))
    return connection_table


@decorators.undoable
def transfert_node_connections(old_node, new_node, suffix='_bs'):
    incoming_connections = get_incoming_connections(old_node)
    outcoming_connections = get_outcoming_connections(old_node)

    logging.info('outcoming_connections:')
    for start, end in outcoming_connections:
        logging.info('{}- {} ({}) -> {} ({})'.format(
            SPACE, start, type(start), end, type(end)))
        node = start.node()
        logging.info('node: {} (type: {})'.format(node, type(node)))
        if node.name() != old_node.name():
            raise NameError(
                'node.name() {} != old_node.name() {}'.format(node, old_node))
        attr_name = start.attrName()
        new_start = pm.Attribute('{}.{}{}'.format(new_node, attr_name, suffix))
        logging.info('{}Connecting {}- {} -> {}'.format(
            SPACE * 2, new_start, end))
        try:
            pm.connectAttr(new_start, end, f=True)

        except Exception as e:
            print e
