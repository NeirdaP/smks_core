"""Extract BlendShapes Module."""
import maya.cmds
from smks_core.utils.python import logging_tools
from smks_core.utils.maya import blendshapes, deformers, shapes

SPACE = ' ' * 4
LOGGER = LOGGER.getLogger("smks_core.rigging")


def extract_blendshapes_from_item(
        item, values=[1], keep_current_weights=False):
    """Extract BlendShapes from Item."""
    maya.cmds.undoInfo(openChunk=True)
    # Get bs_node -------------------------------------------------------------
    bs_nodes = blendshapes.get_blendshapes_nodes_from_item(item)
    if not bs_nodes:
        LOGGER.error('given item ({}) has no blendShape input'.format(item))
        return []
    LOGGER.info('bs_nodes ({}):'.format(len(bs_nodes)))
    extracted_blendshapes = []
    for bs_node in bs_nodes:
        extracted_bs_grp = maya.cmds.createNode(
            'transform', name='{}_extracted_bs_grp'.format(bs_node))
        LOGGER.info('{}- {}'.format(SPACE, bs_node))

        if not maya.cmds.objectType(bs_node) in ('blendShape', 'DPK_bcs'):
            LOGGER.error(
                'given bs_node is not of type blendShape ({})'
                .format(maya.cmds.objectType(bs_node)))
            return []
        # ---------------------------------------------------------------------

        # Disable any other input ---------------------------------------------
        deformers.disable_deformers(item, exclude_types=[])
        # ---------------------------------------------------------------------

        # Get bs_names --------------------------------------------------------
        LOGGER.info('Getting bs_names from bs_node {}...'.format(bs_node))
        bs_names = blendshapes.get_blendshapes_name_from_node(bs_node)
        if not bs_names:
            LOGGER.error('No blendShapes could be found from given node.')
            return []

        maya.cmds.setAttr('{}.envelope'.format(bs_node), 1)
        LOGGER.info('bs_names ({}):'.format(len(bs_names)))
        for bs_name in bs_names:
            LOGGER.info('{}- {}'.format(SPACE, bs_name))

        stored_values = {}
        for bs_name in bs_names:
            attr_name = '{}.{}'.format(bs_node, bs_name)
            if not keep_current_weights:
                # Set all blendshapes to 0
                maya.cmds.setAttr(attr_name, 0)
            stored_values[bs_name] = maya.cmds.getAttr(attr_name)

        for bs_name in bs_names:
            # duplicate item one for each shape active -----------------------
            for value in values:
                maya.cmds.setAttr('{}.{}'.format(bs_node, bs_name), value)
                nice_name = str(bs_name)
                if value != 1:
                    nice_name = '{}{}'.format(bs_name, value)
                duplicates = maya.cmds.duplicate(item, name=nice_name)
                LOGGER.info('duplicates: {}'.format(duplicates))
                extracted_bs = maya.cmds.parent(duplicates, extracted_bs_grp)
                extracted_blendshapes.append(extracted_bs)
            maya.cmds.setAttr(
                '{}.{}'.format(bs_node, bs_name), stored_values.get(bs_name))
            # -----------------------------------------------------------------

        # ---------------------------------------------------------------------

    # Check if ghost shape have been duplicated along with the blendShapes
    ghost_shapes = shapes.get_items_ghost_shapes(bs_names)
    if ghost_shapes:
        LOGGER.info(
            '{} ghost_shapes found. Deleting them...'
            .format(len(ghost_shapes)))
        maya.cmds.delete(ghost_shapes)

    maya.cmds.undoInfo(closeChunk=True)
    return bs_names
