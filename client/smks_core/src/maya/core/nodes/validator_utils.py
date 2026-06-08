# Maya
from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.python import check_type

# Core - Maya
from smks_core.src.maya.core.nodes.rigging_enums import RigDagType
from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform
from smks_core.src.maya.core.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.core.nodes.type_utils import (get_transform_type,
                                                      get_shape_type)
from smks_core.src.maya.rigging.constants import DEFAULT_TRANSFORM_TYPE


def ensure_name_is_dry(dry_node_name: str, dry_state: bool):
    """
    Use this function to ensure that a given name does not exist in Maya.
    Args:
        dry_node_name: Name string to ensure is dry
        dry_state: boolean state for dry mode. True for dry, False for regular.

    Raises:
        NameError: If a node exist with this name.
    """
    if not dry_state:
        return
    check_type(dry_node_name, str, 'dry_node_name')
    existing_nodes = cmds.ls(dry_node_name)
    if existing_nodes:
        raise NameError(f'Expected no existing node, got: '
                        f'{existing_nodes}')


def ensure_names_are_dry(dry_node_names: list[str], dry_state: bool):
    if dry_state:
        for name in dry_node_names:
            ensure_name_is_dry(name, dry_state)


def check_maya_node_name_is_available(node_name: str):
    """
    Function that prevents homonym creation.
    Args:
        node_name:

    Raises:
        NameError: if a node name node_name already exists.
    """
    if maya_node_exists(node_name):
        raise NameError(f'A node named {node_name} already exists.')


def maya_node_exists(attribute: str) -> bool:
    try:
        return cmds.objExists(attribute) or False
    except RuntimeError as e:
        LOGGER.warning(str(e))
        return False


def get_valid_transform_type(transform_type: MayaXform,
                             rig_dag_type: RigDagType) -> MayaXform:
    if not transform_type:
        if rig_dag_type:
            transform_type = get_transform_type(rig_dag_type)
        else:
            transform_type = DEFAULT_TRANSFORM_TYPE
    check_type(transform_type, MayaXform, 'transform_type')
    return transform_type


def get_valid_shape_type(shape_type, rig_dag_type) -> MayaShapeType:
    if not shape_type and rig_dag_type:
        shape_type = get_shape_type(rig_dag_type)

    if shape_type:
        check_type(shape_type, MayaShapeType, 'shape_type')
    return shape_type


def node_exists_and_unique(name: str) -> bool:
    """Returns True only if exactly one node matches the given name."""
    try:
        om2.MSelectionList().add(name)
        return True
    except RuntimeError:
        return False


def node_status(name: str) -> str:
    """Returns 'unique', 'missing', or 'ambiguous'."""
    try:
        sel = om2.MSelectionList()
        sel.add(name)
        return "unique"
    except RuntimeError as e:
        msg = str(e)
        if "More than one" in msg or "multiple" in msg.lower():
            return "ambiguous"
        return "missing"
