from maya import cmds
from pymel import core as pm

from smks_core.src.exceptions import InvalidBlendshapeNodeError

from smks_core.src.smks_utils.logging import LOGGER, SPACE

from smks_core.src.maya.blendshapes import get_history, BLENDSHAPE_TYPES
from smks_core.src.maya.rigging.add_grouped_blendshapes import (
    get_shaped_children, get_hierarchy_dict)
from .nodes.attributes.utils import add_grouped_attrs

# Local Relative Imports
from .constants import PM_BLENDSHAPE_TYPES

def remote_blendshapes(bs_node='', bs_grp='', base_item='', remote_item=None,
                       remote_factor=1.0):
    """Remote blendShapes."""
    if (not bs_node and not bs_grp) or (bs_node and bs_grp):
        LOGGER.error('Please provide either a blendShape node or a bs group')
        return False
    elif bs_grp and not bs_node:
        bs = get_shaped_children(bs_grp)
        hierarchy_dict = get_hierarchy_dict(bs_grp)
        bs_node = pm.blendShape(
            bs, base_item, name='{}_bs_node'.format(base_item))[0]
    elif bs_node and not bs_grp:
        bs_node_exists = pm.objExists(bs_node)
        bs_node_type = pm.objectType(bs_node)
        if not bs_node_exists or bs_node_type != 'blendShape':
            LOGGER.error('Please provide a blendShape node')
            return False
    else:
        LOGGER.error('Unexpected event.')
        return False

    LOGGER.debug('bs_node {}...'.format(bs_node))

    if not remote_item:
        remote_item = pm.createNode('transform', name='{}_remote_null')

    # Get bs_names --------------------------------------------------------
    LOGGER.debug('Getting bs_names from bs_node {}...'.format(bs_node))
    bs_names = get_blendshapes_name_from_node(bs_node)
    if not bs_names:
        LOGGER.error('No blendShapes could be found from given node.')
        return False

    add_grouped_attrs(remote_item, hierarchy_dict,
                      search_replace={'_bs_grp': ''})

    for bs_name in bs_names:
        # Add attr to remotely control the blendshape
        remote_attr = pm.PyNode(f'{remote_item}.{bs_name}')
        bs_attr = pm.PyNode(f'{bs_node}.{bs_name}')
        LOGGER.debug(f'bs_attr: {bs_attr}')

        if remote_factor != 1.0:
            # Create mult double linear
            mult = pm.createNode('multDoubleLinear', name=f'{bs_name}_mult')
            remote_attr.connect(mult.input1)
            mult.input2.set(remote_factor)
            mult.output.connect(bs_attr)
        else:
            remote_attr.connect(bs_attr)

    pm.select(remote_item, replace=True)


def get_blendshapes_name_from_node(bs_node):
    try:
        is_valid_bs_node(bs_node)
    except InvalidBlendshapeNodeError:
        raise InvalidBlendshapeNodeError(
            'given bs_node is not of type blendShape ({})'
            .format(cmds.objectType(bs_node)))
    return pm.listConnections(bs_node.inputTarget)
    # listAttr is non reliable with blendshapes that have a namespace
    # return cmds.listAttr("{}.weight".format(bs_node), m=True)


def get_static_blendshapes(bs_node, indent=0):
    is_valid_bs_node(bs_node)
    blendshape_names = get_blendshapes_name_from_node(bs_node)
    amount = 0
    if blendshape_names:
        amount = len(blendshape_names)
    LOGGER.debug("{}bs_node '{}' has {} blendshapes".format(
        SPACE * (indent + 0), bs_node, amount))
    for bs_name in blendshape_names:
        LOGGER.debug('{}- {}'.format(SPACE * (indent + 1), bs_name))

    connections = cmds.listConnections(bs_node)
    cn_amount = 0
    if connections:
        cn_amount = len(connections)
    LOGGER.debug("{}bs_node '{}' has {} connections".format(
        SPACE * (indent + 0), bs_node, cn_amount))
    static_blendshapes = []
    for connection in connections:
        for bs_name in blendshape_names:
            if bs_name in connection:
                LOGGER.debug('{}- {}'.format(SPACE * (indent + 1), bs_name))
                history_nodes = get_history(connection, indent=(indent + 1))
                if not history_nodes:
                    LOGGER.debug('{}{} has no history'.format(
                        SPACE * (indent + 2), connection))
                    static_blendshapes.append(connection)
    LOGGER.debug("{}bs_node has {} static_blendshapes".format(
        SPACE * (indent), len(static_blendshapes)))
    for bs in static_blendshapes:
        LOGGER.debug('{}- {}'.format(SPACE * (indent + 1), bs))
    return static_blendshapes


def is_valid_bs_node(bs_node):
    LOGGER.info('bs_node: {}'.format(bs_node))
    LOGGER.info('pm.objectType(bs_node): {}'.format(pm.objectType(bs_node)))
    LOGGER.info('type(bs_node): {}'.format(type(bs_node)))

    if type(bs_node) not in PM_BLENDSHAPE_TYPES:
        raise InvalidBlendshapeNodeError(
            "bs_node '{}' is not of a valid type {}".format(
                bs_node, BLENDSHAPE_TYPES))
    return True


def delete_static_blendshapes(bs_node, indent=0):
    is_valid_bs_node(bs_node)
    cmds.delete(get_static_blendshapes(bs_node))
