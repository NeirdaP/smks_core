# Maya
from maya import cmds

# Pymel
from pymel import core as pm

# Core
from smks_core.src.exceptions import InvalidBlendshapeNodeError

from smks_core.src.smks_utils.logging import LOGGER, SPACE

from smks_core.src.maya.nodes.deformers.tools import disable_deformers
from smks_core.src.maya.rigging.add_grouped_blendshapes import (
    get_shaped_children, get_hierarchy_dict)

# Local Relative Imports
from .constants import PM_BLENDSHAPE_TYPES
from .nodes.attributes.utils import add_grouped_attrs
from .nodes.dag.safe_duplicate import safe_duplicate
from .nodes.dag.shapes.utils import get_items_ghost_shapes
from ...maya.decorators import undoable
from ...maya.naming_conventions import DEFAULT_NAMING_CONVENTION
from ...maya.nodes.rigging.enums import RigDagType
from smks_core.src.maya.nodes.blendshape_utils import (add_input_blendshape,
                                                       BLENDSHAPE_TYPES,
                                                       get_blendshapes_nodes_from_item,
                                                       get_history)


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


def extract_blendshapes_from_item(item, values=[1],
                                  keep_current_weights=False):
    """Extract BlendShapes from Item."""
    cmds.undoInfo(openChunk=True)
    # Get bs_node -------------------------------------------------------------
    bs_nodes = get_blendshapes_nodes_from_item(item)
    if not bs_nodes:
        LOGGER.error(f'given item ({item}) has no blendShape input')
        return []
    LOGGER.info('bs_nodes ({}):'.format(len(bs_nodes)))
    extracted_blendshapes = []
    for bs_node in bs_nodes:
        extracted_bs_grp = cmds.createNode('transform',
                                         name=f'{bs_node}_extracted_bs_grp')
        LOGGER.info('{}- {}'.format(SPACE, bs_node))

        if not cmds.objectType(bs_node) in ('blendShape', 'DPK_bcs'):
            LOGGER.error(
                'given bs_node is not of type blendShape ({})'
                .format(cmds.objectType(bs_node)))
            return []
        # ---------------------------------------------------------------------

        # Disable any other input ---------------------------------------------
        disable_deformers(item, exclude_types=[])
        # ---------------------------------------------------------------------

        # Get bs_names --------------------------------------------------------
        LOGGER.info('Getting bs_names from bs_node {}...'.format(bs_node))
        bs_names = get_blendshapes_name_from_node(bs_node)
        if not bs_names:
            LOGGER.error('No blendShapes could be found from given node.')
            return []

        cmds.setAttr('{}.envelope'.format(bs_node), 1)
        LOGGER.info('bs_names ({}):'.format(len(bs_names)))
        for bs_name in bs_names:
            LOGGER.info('{}- {}'.format(SPACE, bs_name))

        stored_values = {}
        for bs_name in bs_names:
            attr_name = '{}.{}'.format(bs_node, bs_name)
            if not keep_current_weights:
                # Set all blendshapes to 0
                cmds.setAttr(attr_name, 0)
            stored_values[bs_name] = cmds.getAttr(attr_name)

        for bs_name in bs_names:
            # duplicate item one for each shape active -----------------------
            for value in values:
                cmds.setAttr(f'{bs_node}.{bs_name}', value)
                nice_name = str(bs_name)
                if value != 1:
                    nice_name = f'{bs_name}{value}'
                duplicates = cmds.duplicate(item, name=nice_name)
                LOGGER.info('duplicates: {}'.format(duplicates))
                extracted_bs = cmds.parent(duplicates, extracted_bs_grp)
                extracted_blendshapes.append(extracted_bs)
            cmds.setAttr(f'{bs_node}.{bs_name}', stored_values.get(bs_name))
            # -----------------------------------------------------------------

        # ---------------------------------------------------------------------

    # Check if ghost shape have been duplicated along with the blendShapes
    ghost_shapes = get_items_ghost_shapes(bs_names)
    if ghost_shapes:
        LOGGER.info(
            f'{len(ghost_shapes)} ghost_shapes found. Deleting them...')
        cmds.delete(ghost_shapes)

    cmds.undoInfo(closeChunk=True)
    return bs_names


@undoable
def add_smart_input_blendshape(item):
    """
    Create a new safe duplicate (after temporarily disabling all deformers)
    and connect it as an blendshape of given item.
    """

    """Add Smart Input blendshapes."""
    # LOGGER.debug('Disabling every deforming input node first...')
    # # get inputs
    # LOGGER.debug('{}listing item {} history...'.format(SPACE, item))
    # input_nodes = pm.listHistory(item)
    # envelope_attrs = []
    # for input_node in input_nodes:
    #     node_type = pm.objectType(input_node)
    #     LOGGER.debug('{}- {} (type: {})'.format(
    #         SPACE * 2, input_node, node_type))
    #     envelope_attr = '.'.join([input_node, 'envelope'])
    #     LOGGER.debug('{}Looking for envelope_attr {}'.format(
    #         SPACE * 3, envelope_attr))
    #     if pm.objExists(envelope_attr):
    #         envelope_attrs.append(envelope_attr)
    #         LOGGER.debug('{}Setting enveloppe attr {} to 0...'.format(
    #             SPACE * 4, envelope_attr))
    #         pm.setAttr(envelope_attr, 0)
    #     else:
    #         LOGGER.debug('{}No such attribute.'.format(SPACE * 4))

    # LOGGER.debug('Duplicating item to create input_bs...')
    # short_name = item.split('|')[-1]
    # input_bs = pm.duplicate(
    #     item, rr=True, n='{}_input_bs'.format(short_name))[0]
    # LOGGER.debug('{}input_bs: {}'.format(SPACE, input_bs))
    pm.select(clear=True)
    input_bs = safe_duplicate(item, 'input_bs')
    bs_node = add_input_blendshape(input_bs, item)
    # for attr in envelope_attrs:
    #     pm.setAttr(attr, 1)
    return input_bs, bs_node


@undoable
def add_output_blendshape(item, naming_convention=DEFAULT_NAMING_CONVENTION):
    """
    Create a new safe duplicate (after temporarily disabling all deformers)
    and connect given item as an active blendshape of this new duplicate.
    """
    pm.select(clear=True)
    output_bs = safe_duplicate(item)
    new_name = naming_convention.get_name(f'{item}', RigDagType.OUTPUT_BS)
    pm.rename(output_bs, new_name)
    LOGGER.debug('output_bs: {}'.format(output_bs))
    LOGGER.debug('item: {}'.format(item))
    bs_node = add_input_blendshape(item, output_bs)
    LOGGER.debug('bs_node: {}'.format(bs_node))
    return output_bs, bs_node


@undoable
def add_smart_input_blendshapes(items):
    """Add smart Input Blendshapes."""
    selection = pm.ls(sl=True)
    pm.select(clear=True)
    bs_nodes = []
    input_bses = []
    for item in items:
        input_bs, bs_node = add_smart_input_blendshape(item)
        input_bses.append(input_bs)
        bs_nodes.append(bs_node)

    pm.select(selection, replace=True)
    return input_bses, list(set(bs_nodes))
