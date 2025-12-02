from maya import cmds

from smks_core.src.exceptions import InvalidBlendshapeNodeError
from smks_core.src.smks_utils.logging import LOGGER, get_
from smks_core.src.maya.core.nodes.dg.enums import MayaDgType

# Local Relative Imports
from .constants import BLENDSHAPE_TYPES
from .enums import MayaDeformerType, MayaPlugInDeformerType


def get_value_duplicate(geometry: str,
                        bs_node: str,
                        input_target_name: str,
                        value: float,
                        parent: str=None) -> str:

    if "|" in input_target_name:
        raise ValueError(f"Expected and input_target_name, got: "
                         f"{input_target_name} containing '|'.")

    duplicate_name = input_target_name
    if value != 1:
        duplicate_name = f'{input_target_name}_{value}'

    attribute = f'{bs_node}.{input_target_name}'
    LOGGER.info(f'{attribute=}')
    cmds.setAttr(attribute, value)
    cmds.refresh()
    duplicates = cmds.duplicate(geometry, name=duplicate_name)
    LOGGER.info(f'{duplicates=}')
    if parent:
        duplicates = cmds.parent(duplicates, parent)
    if not len(duplicates) == 1:
        raise ValueError(f"Expected only one duplicate, got: {duplicates=}.")
    return duplicates[0]  # return renamed duplicate after parent.


def get_weight_names_from_blendshape_node(bs_node: str) -> list[str]:
    """
    Args:
        bs_node:

    Returns:
        Names of the weight attributes from the blendShape node whether a
        geometry exists for it or not in the scene. Guaranteed namespace free.
    """
    ensure_is_valid_bs_node(bs_node)
    LOGGER.info(f'Getting weight names from bs_node {bs_node}...')
    return cmds.listAttr(f"{bs_node}.w", m=True)


def get_input_target_transforms_from_blendshape_node(bs_node: str):
    """
    Returns:
        Transforms with potential namespaces
    """
    ensure_is_valid_bs_node(bs_node)
    return cmds.listConnections(f"{bs_node}.inputTarget")


def _initialize_bs_node(bs_node: str, weight_names: list[str],
                        preserve_current_weights: bool) -> dict[str: float]:
    """
    Make sure that the blendShape node is actively deforming (envelope set
    to 1).
    Args:
        bs_node: blendShape node.
        weight_names: list of blendShape weight attribute names.
        preserve_current_weights: set to True to store the currentWeights in
        order to restore them afterward.

    Returns:
        dict of stored values for each input target name
    """
    cmds.setAttr(f'{bs_node}.envelope', 1)
    stored_weights = {}
    LOGGER.info(f"{bs_node=}")
    for bs_name in weight_names:
        LOGGER.info(f"{bs_name=}")
        attr_name = f'{bs_node}.{bs_name}'
        current_weight = cmds.getAttr(attr_name)
        if preserve_current_weights:
            stored_weights[bs_name] = current_weight
        cmds.setAttr(attr_name, 0)
    return stored_weights


def ensure_is_valid_bs_node(bs_node: str):
    node_type = cmds.objectType(bs_node)
    if not node_type in BLENDSHAPE_TYPES:
        raise InvalidBlendshapeNodeError(
            f"Expected a blendshapeNode, got '{bs_node}' of type: {node_type}")
    return True


def get_blendshapes_nodes_from_item(geometry: str) -> list[str]:
    """Return a list of blendshape nodes affecting given item."""
    LOGGER.info(f"Getting blendshape nodes from item {geometry}...")

    # Get Shapes
    shapes = cmds.listRelatives(geometry, shapes=True, fullPath=True)
    if not shapes:
        LOGGER.error("Given item has no shape")
        return []
    LOGGER.info(f'shapes {len(shapes)}')

    # Get Connections
    connections = []
    for shape in shapes:
        shape_connections = cmds.listConnections(shape)
        if shape_connections:
            connections.extend(shape_connections)

    if not connections:
        LOGGER.error("Given item has no connections")
        return []
    else:
        LOGGER.info(f'connections {len(connections)}')
        for connection in connections:
            LOGGER.info(f'{get_(1)}- {connection}')

        object_sets = set(cmds.ls(connections,
                                  type=MayaDgType.OBJECT_SET.value))
        if not object_sets:
            LOGGER.error("Given item belongs to no object_set")
            return []
        LOGGER.info(f'object_sets {len(object_sets)}')
        set_connections = []
        for object_set in object_sets:
            LOGGER.info(f'{get_(1)}- {object_set}')
            set_connections.extend(cmds.listConnections(object_set))

        bs_nodes = []
        bcs_nodes = []
        if set_connections:
            bs_nodes = cmds.ls(set_connections,
                               type=MayaDeformerType.BLENDSHAPE.value)
            try:
                bcs_nodes = cmds.ls(set_connections,
                                    type=MayaPlugInDeformerType.BCS.value)
            except Exception as e:
                print(e)

        if bs_nodes:
            LOGGER.info(f'Found {len(bs_nodes)} bs_nodes')
            for bs_node in bs_nodes:
                LOGGER.info(f'{get_(1)}- {bs_node}')

        if bcs_nodes:
            LOGGER.info(f'Found {len(bcs_nodes)} bcs_nodes')
            for bcs_node in bcs_nodes:
                LOGGER.info(f'{get_(1)}- {bcs_node}')
        return bs_nodes + bcs_nodes
