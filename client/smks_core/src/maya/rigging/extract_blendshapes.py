"""Extract BlendShapes Module."""
import maya.cmds as mc
from smks_core.src.logging.constants import SPACE
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.blendshapes import (get_blendshapes_nodes_from_item,
                                            get_blendshapes_name_from_node)
from smks_core.src.maya.nodes.dag.shapes.get.pymel import (
    get_items_ghost_shapes)
from smks_core.src.maya.nodes.deformers.tools import disable_deformers


# from smks_core.src.maya import (get_blendshapes_nodes_from_item,
#                                 get_blendshapes_name_from_node)
# from smks_core.src.maya import disable_deformers
# from smks_core.src.maya import get_items_ghost_shapes


def extract_blendshapes_from_item(item, values=[1],
                                  keep_current_weights=False):
    """Extract BlendShapes from Item."""
    mc.undoInfo(openChunk=True)
    # Get bs_node -------------------------------------------------------------
    bs_nodes = get_blendshapes_nodes_from_item(item)
    if not bs_nodes:
        LOGGER.error(f'given item ({item}) has no blendShape input')
        return []
    LOGGER.info('bs_nodes ({}):'.format(len(bs_nodes)))
    extracted_blendshapes = []
    for bs_node in bs_nodes:
        extracted_bs_grp = mc.createNode('transform',
                                         name=f'{bs_node}_extracted_bs_grp')
        LOGGER.info('{}- {}'.format(SPACE, bs_node))

        if not mc.objectType(bs_node) in ('blendShape', 'DPK_bcs'):
            LOGGER.error(
                'given bs_node is not of type blendShape ({})'
                .format(mc.objectType(bs_node)))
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

        mc.setAttr('{}.envelope'.format(bs_node), 1)
        LOGGER.info('bs_names ({}):'.format(len(bs_names)))
        for bs_name in bs_names:
            LOGGER.info('{}- {}'.format(SPACE, bs_name))

        stored_values = {}
        for bs_name in bs_names:
            attr_name = '{}.{}'.format(bs_node, bs_name)
            if not keep_current_weights:
                # Set all blendshapes to 0
                mc.setAttr(attr_name, 0)
            stored_values[bs_name] = mc.getAttr(attr_name)

        for bs_name in bs_names:
            # duplicate item one for each shape active -----------------------
            for value in values:
                mc.setAttr(f'{bs_node}.{bs_name}', value)
                nice_name = str(bs_name)
                if value != 1:
                    nice_name = f'{bs_name}{value}'
                duplicates = mc.duplicate(item, name=nice_name)
                LOGGER.info('duplicates: {}'.format(duplicates))
                extracted_bs = mc.parent(duplicates, extracted_bs_grp)
                extracted_blendshapes.append(extracted_bs)
            mc.setAttr(f'{bs_node}.{bs_name}', stored_values.get(bs_name))
            # -----------------------------------------------------------------

        # ---------------------------------------------------------------------

    # Check if ghost shape have been duplicated along with the blendShapes
    ghost_shapes = get_items_ghost_shapes(bs_names)
    if ghost_shapes:
        LOGGER.info(
            f'{len(ghost_shapes)} ghost_shapes found. Deleting them...')
        mc.delete(ghost_shapes)

    mc.undoInfo(closeChunk=True)
    return bs_names
