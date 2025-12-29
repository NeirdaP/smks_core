# Maya
from maya import cmds

# Pymel
from pymel import core as pm
from pymel.core import PyNode

# Core - Utils
from smks_core.src.smks_utils.linguistics import plural
from smks_core.src.smks_utils.logging import LOGGER, SPACE
from smks_core.src.smks_utils.python import check_type

# Core - Maya
from smks_core.src.maya.decorators import undoable_break
from smks_core.src.maya.rigging.matrix_switch import connect_control_attr

# Core - Maya - Nodes
from smks_core.src.maya.core.nodes.dag.hierarchy import add_nulls
from smks_core.src.maya.core.nodes.dg import MayaDgType
from smks_core.src.maya.core.nodes.dg.dg_create import create_matrix_nodes

# Local Relative Imports
from .attributes.utils import add_control_attr
from .selection import get_selected_transforms, select_items


def get_maya_nodes(node_type: MayaDgType=None) -> list[PyNode]:
    if node_type in MayaDgType:
        node_types = [node_type.value]
    elif isinstance(node_type, (tuple, list)):
        node_types = [_.value for _ in node_type]
    else:
        raise TypeError(f'Expected node_type of type (MayaNodeType, list, '
                        f'tuple), got: {node_type} of type: {type(node_type)}')
    return pm.ls(type=node_types, sl=True)


def add_null_parents_to_selected_transforms():
    """Create nulls above selected transforms."""
    selected_transforms = get_selected_transforms()
    nulls = add_nulls(selected_transforms)
    LOGGER.info(f"Created {len(nulls)} null{plural(nulls)} from"
                f" {len(selected_transforms)} selected transforms.")
    select_items(selected_transforms)


@undoable_break
def matrix_switch(leaders, follower, controller=None, default_leader_index=0,
                  t=True, r=True, s=True, sh=True, use_prefix=True):
    if not leaders:
        raise RuntimeError('No leader provided')
    if not follower:
        raise RuntimeError('No follower provided')
    for leader in leaders:
        if not cmds.objExists(leader):
            raise RuntimeError(f'leader {leader} does not exist')
    if not cmds.objExists(follower):
        raise RuntimeError(f'follower {follower} does not exist')

    LOGGER.debug(f'{SPACE}leaders: {leaders}')
    LOGGER.debug(f'{SPACE}follower: {follower}')

    if not controller:
        controller = follower

    prefix = ''
    if use_prefix:
        prefix = follower
        LOGGER.debug(f'Using prefix: {prefix}')
    control_attr = add_control_attr(controller, leaders, default_leader_index,
                                    prefix=prefix)

    decompose_matrix_nodes = {}
    for leader in leaders:
        mult_matrix, decompose_matrix = create_matrix_nodes(leader, follower)
        decompose_matrix_nodes[leader] = decompose_matrix

    connect_control_attr(leaders, follower, control_attr,
                         decompose_matrix_nodes, t=t, r=r, s=s, sh=sh)


def get_connected_nodes_of_type(node: str, node_type: MayaDgType):
    check_type(node_type, MayaDgType, 'node_type')
    str_node_type = node_type.value
    LOGGER.info(f'Getting connected nodes of type: {str_node_type} from node: '
                f'{node}...')
    # return list(set(node.listConnections(node, type=str_node_type)))
    return list(set(cmds.listConnections(node, type=str_node_type) or []))


def get_connected_make_nurb_sphere_nodes(node: str):
    return get_connected_nodes_of_type(node, MayaDgType.MAKE_NURB_SPHERE)


def get_multiple_shaped_items(items=None):
    if items is None:
        items = []
    multiple_shaped_items = []
    if not items:
        items = pm.ls(type='transform')
    LOGGER.info(len(items))
    for item in items:
        shapes = item.getShapes()
        if len(shapes) > 1:
            multiple_shaped_items.append(item)

    for item in multiple_shaped_items:
        LOGGER.info(str(item))
    return multiple_shaped_items


def add_circle_shape_to_joint(joint):
    """
    Add a NurbsCircle shape to given joint.
    Args:
        joint:

    Returns:

    """
    assert isinstance(joint, pm.nt.Joint), f'Expected joint, got: {joint}.'
    shape = pm.createNode('nurbsCurve', p=joint, n=f'{joint}Shape')
    circle_node = pm.createNode('makeNurbCircle', n=f'{joint}_mnc')
    circle_node.outputCurve.connect(shape.create)
    joint.radius.connect(circle_node.radius)
    shape.lineWidth.set(8)


def add_circle_shape_to_joints(joints):
    for joint in joints:
        add_circle_shape_to_joint(joint)
