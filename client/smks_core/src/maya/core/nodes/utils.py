# Standard Libraries
import os
from collections import OrderedDict

# Maya
from maya import cmds, mel

# Pymel
from pymel import core as pm
from pymel.core import PyNode

# Core - Utils
from smks_core.src.smks_utils.files import write_json_file
from smks_core.src.smks_utils.logging import LOGGER, SPACE
from smks_core.src.smks_utils.python import check_type
from smks_core.src.smks_utils.maths import AXES


# Core - Maya
from smks_core.src.maya.decorators import undoable

# Local Relative Imports
from .attributes import (XFORM_ATTRIBUTES, is_connectable_attribute,
                         lock_attributes, set_attr, connect_transform_attributes)
from .attributes.connections import connect_attributes
from .attributes.utils import set_attribute
from .builder import create_node
from .dag.hierarchy import add_null
from .dag.shapes.nurbs import get_curve_scripts
from .dg import MayaDgType
from .dg.enums import MayaDgType
from .xforms.cmds import get_world_matrix, set_world_matrix, get_world_position
from .xforms.enums import MayaXform
from .xforms.rotate_orders import RO_ATTR, set_rotate_orders_display


def ensure_node_is_unlocked(node: str) -> bool:
    """
    Make sure that node is unlocked and return its previous lock_state for
    later relock action.
    Args:
        node: node to unlock and get lock_state from.

    Returns:
        Initial lock state
    """
    lock_state = cmds.lockNode(node, query=True, lock=True)[0]
    if lock_state:
        cmds.lockNode(node, lock=False)
    return lock_state


def restore_node_lock_state(node: str, lock_state: bool):
    if lock_state:
        cmds.lockNode(node, lock=lock_state)


def ensure_nodes_are_unlocked(nodes: list[str]) -> dict[str, bool]:
    node_lock_states = OrderedDict()
    for node in nodes:
        check_type(node, str)
        node_lock_states[node] = ensure_node_is_unlocked(node)
    return node_lock_states


def restore_node_lock_states(node_lock_states: dict[str, bool]):
    for node, lock_state in node_lock_states.items():
        check_type(node, str)
        restore_node_lock_state(node, lock_state)


def unlock_node(node: str, recursive: bool=True):
    """
    Recursively unlocks all nodes in a hierarchy starting from the root node.
    Args:
        node:
        recursive:

    Returns:

    """
    cmds.lockNode(node, lock=False)
    if recursive:
        for child in cmds.listRelatives(node, children=True) or []:
            unlock_node(child)

def maya_node_exists(attribute: str) -> bool:
    try:
        return cmds.objExists(attribute) or False
    except RuntimeError as e:
        LOGGER.warning(str(e))
        return False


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


def lock_node(item, state):
    if not cmds.objExists(item):
        raise RuntimeError(f'item {item} does not exist.')
    action = '{}lock'.format((1 - state) * 'un')
    node_state = cmds.lockNode(item, q=True)[0]
    if node_state != state:
        cmds.lockNode(item, lock=state)


def lock_nodes(items, state):
    for item in items:
        lock_node(item, state)


def delete_unused_nodes():
    mel.eval('MLdeleteUnused;')
    return 0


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


@undoable
def export_curve_scripts(items, destination_file_path=None,
                         progress_callback=None):
    """Export Curve Scripts."""
    curve_scripts_dict = get_curve_scripts(items)

    # Verify that destination_file_path is not empty
    if not destination_file_path:
        raise RuntimeError(
            "Can't export animation to an empty location.")

    # Check if destination_file_path already exists
    override = 1
    if os.path.isfile(destination_file_path):
        message = "destination_file_path '{}' already exists.".format(
            destination_file_path)
        if override:
            cmds.warning(message + "\nOverriding it...")
        else:
            raise RuntimeError(message + "\nSaving aborted.".format(
                destination_file_path))

    # Get items to save
    if not items:
        raise RuntimeError(
            "No item given to export curve scripts from.")

    # get_items_anim_data #################################################
    if progress_callback:
        # 1: get_items_anim_data
        LOGGER.debug(
            'progress_callback: {}'.format(progress_callback))
        progress_callback(
            maximum=10000,
            progress=0,
            label_text='Getting items animation data...')

    LOGGER.debug('curve_scripts_dict: {}'.format(curve_scripts_dict))

    # Write file ##########################################################
    if progress_callback:
        # 2: file
        progress_callback(
            maximum=10000,
            progress=9000,
            label_text='Writing file...')
    if write_json_file(
            curve_scripts_dict,
            destination_file_path,
            progress_callback=progress_callback):
        LOGGER.debug('Succesfully Exported Animation Data.')
        LOGGER.debug(destination_file_path)
        return True
    else:
        return False


def get_all_anim_controllers_name() -> list[str]:
    return cmds.ls('*_anim', type=[MayaXform.TRANSFORM.value,
                                   MayaXform.JOINT.value])


def lock_rig(self):
    self.log.info('Locking Rig...')
    items_to_lock = cmds.ls('*_null', '*_grp', '*_msh',
                            r=True, type='transform')
    if items_to_lock:
        self.log.info(f'Locking {len(items_to_lock)} nulls and '
                      f'{len(items_to_lock)} grps...')
        for transform in items_to_lock:
            self.log.info(f'Locking {transform}\'s attrs...')
            attrs = []
            for channel in 'trs':
                for axis in 'xyz':
                    attrs.append(f'{transform}.{channel}{axis}')
            for attr in attrs:
                try:
                    # print(f'Locking attr: {attr}...')
                    lock_attributes((attr, ), lock=True)
                except RuntimeError as e:
                    self.log.error(f'{e}')


def multiply_double_attributes(attr_1: float | int | str,
                               attr_2: float | int | str,
                               extra_part: str=None) -> tuple[str, str]:
    """
    Create a multDoubleLinear node to get the result of a multiplication
    between given attributes attr_1 and attr_2 and return the output attr.
    Args:
        attr_1:
        attr_2:
        extra_part:

    Returns:
        multiplication result attribute and multDoubleLinear node
    """
    mdl = create_node(MayaDgType.MULT_DOUBLE_LINEAR,'',
                      extra_part=extra_part)
    for i, input_obj in enumerate([attr_1, attr_2]):
        mdl_input_attr = f'{mdl}.input{i + 1}'
        if isinstance(input_obj, str):
            if not cmds.objExists(input_obj):
                raise ValueError(f'Expected an existing attribute, got: '
                                 f'{input_obj}')
            cmds.connectAttr(input_obj, mdl_input_attr)
        else:
            cmds.setAttr(mdl_input_attr, input_obj)

    return f'{mdl}.output', mdl


def ensure_node_exists(node_name: str):
    """
    Args:
        node_name: name of the node to check.

    Raises:
        ValueError: if node does not exist in the scene.
    """
    if not cmds.objExists(node_name):
        raise ValueError(f'Node {node_name} does not exist.')


def ensure_unique_node_name(node_name: str):
    """
    Args:
        node_name:

    Raises:
        ValueError: if given node name has homonyms
    """
    homonyms = cmds.ls(node_name)
    amount = len(homonyms)
    if amount > 1:
        raise ValueError(f'Expected only one node named: {node_name} got '
                         f'{amount}: {homonyms}')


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


@undoable
def create_3_points_plane(items):
    """create a polyplane from 3 given items."""

    # items = cmds.ls(sl=True, fl=True)
    if not items:
        raise RuntimeError('Please provide 3 items.')
    if len(items) != 3:
        raise RuntimeError('Please provide 3 items.')

    for i, item in enumerate(items):
        if i == 0:
            matrix = cmds.xform(item, q=True, ws=True, matrix=True)
            plane_tr, plane_shape = cmds.polyPlane(sx=1, sy=1)
            cmds.polyMergeVertex('{}.vtx[2:3]'.format(plane_tr),
                               alwaysMergeTwoVertices=True)
            cmds.xform(plane_tr, ws=True, matrix=matrix)
        pos = cmds.xform(item, q=True, ws=True, t=True)

        vertex = '{}.vtx[{}]'.format(plane_tr, i)
        cmds.xform(vertex, ws=True, t=pos)

        LOGGER.info('{}: {}'.format(item, pos))


def _set_item_rotate_order(item_name: str, ro_value: int, namespace: str):
    pre_wmtx = get_world_matrix(item_name)  # Store pre world matrix

    ro_attribute = f'{namespace}{item_name}.{RO_ATTR}'

    set_rotate_orders_display([item_name, ])

    try:
        # pre_wmtx = cmds.xform(item_name, q=True, ws=True, matrix=True)

        # ro_attribute.set(ro_value)
        cmds.setAttr(ro_attribute, ro_value)
    except Exception as e:
        LOGGER.error(e)
        # raise

    # post_wmtx = cmds.xform(item_name, q=True, ws=True, matrix=True)
    post_wmtx = get_world_matrix(item_name)  # get post world matrix for check

    i = 0

    # Store a boolean True if post value is different from pre matrix
    # value and False otherwise
    matrix_mismatch = []

    # Store a boolean True for each connectable xform attribute
    connectable_xforms = []

    for pre, post in zip(pre_wmtx, post_wmtx):

        for attr in XFORM_ATTRIBUTES:
            xform_attr = f'{item_name}.{attr}'
            connectable_xforms.append(is_connectable_attribute(xform_attr))

        if pre != post:
            matrix_mismatch.append(pre != post)
        i += 1

    # If any value mismatch between pre and post matrix occurred
    if any(matrix_mismatch):

        # If all xform attributes are connectable
        if all(connectable_xforms):
            # cmds.xform(item_name, ws=True, matrix=pre_wmtx)
            set_world_matrix(item_name, pre_wmtx)

        else:
            raise ValueError(f'Values are different and xforms are '
                             f'not connectable!')


@undoable
def set_rotate_orders(rotate_order_table: dict[str, int], namespace: str =''):
    """

    Args:
        rotate_order_table: dict of rotate order values to assign to each
        given key controller
        namespace:

    Returns:

    """
    if namespace and ':' not in namespace:
        raise NameError(f"Expected a namespace including ':', "
                        f"got '{namespace}'.")

    missing_items = []
    for item_name, ro_value in rotate_order_table.items():
        try:
            _set_item_rotate_order(item_name, ro_value, namespace)
        except Exception as e:
            missing_items.append([item_name, str(e)])
            # raise e

    if missing_items:
        LOGGER.info(
            f'{len(missing_items)}/{len(list(rotate_order_table.keys()))} '
            f'items were missing:')
        for item, message in missing_items:
            LOGGER.info(f'{SPACE}- {item} ({message})')


def get_connected_nodes_of_type(node: PyNode, node_type: MayaDgType):
    check_type(node_type, MayaDgType, 'node_type')
    str_node_type = node_type.value
    LOGGER.info(f'Getting connected nodes of type: {str_node_type} from node: '
                f'{node}...')
    return list(set(node.listConnections(node, type=str_node_type)))


def get_connected_make_nurb_sphere_nodes(node):
    # LOGGER.info(f'MayaDgType.MAKE_NURB_SPHERE: {MayaDgType.MAKE_NURB_SPHERE}')
    # LOGGER.info(f'type(MayaDgType.MAKE_NURB_SPHERE):'
    #             f' {type(MayaDgType.MAKE_NURB_SPHERE)}')
    return get_connected_nodes_of_type(node, MayaDgType.MAKE_NURB_SPHERE)


def connect_items(item, controller, tolerance=0.0001):
    # Check if resetting item with a null is necessary-------------
    if not isinstance(tolerance, float):
        raise TypeError('Expected a tolerance of type float, got: {}'.format(
            type(tolerance)))
    reset_item = False
    for channel in 'trs':
        for axis in AXES:
            attr = pm.PyNode(f'{item}.{channel}{axis}')
            value = attr.get()
            if not -tolerance <= value <= tolerance:
                reset_item = True
    if reset_item:
        add_null(item)

    # TODO - Remove old code when tested.
    # for attr in 'trs':
    #     for axis in AXES:
    #         source = f'{controller.nodeName()}.{attr}{axis}'
    #         destination = f'{item.nodeName()}.{attr}{axis}'
    #         LOGGER.info(f'Connecting {source} -> {destination}')
    #         pm.connectAttr(source, destination)
    connect_transform_attributes(controller, item, channels='trs')


def connect_mult(input1, input2, name, operation=1):
    """
    Create a multiplyDivide node,
    If operation is set to 1 (Default), set to Multiply mode and connect given
    arguments so that:
        output = input1 * input 2

    If operation is set to 2, set to Divide mode and connect given
    arguments so that:
        output = input1 / input 2

    If operation is set to 3, set to Power mode and connect given
    arguments so that:
        output = input1 ^ input 2
    Args:
        input1:
        input2:
        name:
        operation:

    Returns:

    """
    mult = pm.createNode(MayaDgType.MULTIPLY_DIVIDE.value, n=name)
    mult.operation.set(operation)
    set_attr(attribute=mult.input1, input=input1)
    set_attr(attribute=mult.input2, input=input2)
    return mult.output


def parent_locked_transforms(transforms: list[str]):
    print(f'transforms: {transforms}')
    check_type(transforms, list, 'transforms')
    amount = len(transforms)
    if not amount > 1:
        raise ValueError('Expected at least two transform nodes to parent, '
                         f'got {amount}: {transforms}')
    node_lock_states = ensure_nodes_are_unlocked(transforms)
    print(node_lock_states)
    print(transforms)
    for transform in transforms:
        print(f'transform: {transform} - Exists: {cmds.objExists(transform)}')
        print(f'cmds.ls({transform}): {cmds.ls(transform)}')
    cmds.parent(transforms)
    restore_node_lock_states(node_lock_states)


def get_distance_between_items(item_a: str, item_b: str):
    """
    Args:
        item_a: transform or shape component
        item_b: transform or shape component

    Returns:
        The float distance between item_a and item_b
    """
    pos_a = get_world_position(item_a)
    pos_b = get_world_position(item_b)
    return pos_a.distance_to(pos_b)


def get_blend_matrix_attr(transform_a: str, transform_b: str,
                          core_name: str) -> str:
    """
    Args:
        transform_a:
        transform_b:
        core_name:

    Returns:

    """
    bm = create_node(MayaDgType.BLEND_MATRIX, core_name)
    set_attribute(bm, "envelope", 0.5)  # set to average
    connect_attributes(f"{transform_a}.worldMatrix[0]", f"{bm}.inputMatrix")
    connect_attributes(f"{transform_b}.worldMatrix[0]",
                       f"{bm}.target[0].targetMatrix")
    return f"{bm}.outputMatrix"


def get_mult_double_attr(input_1: float | int | str,
                         input_2: float | int | str,
                         core_name: str) -> str:
    """
    Create a multDoubleLinear node to get the result of a multiplication
    between given attributes attr_1 and attr_2 and return the output attr.
    Args:
        input_1: can either be a value or an attribute.
        input_2: can either be a value or an attribute.
        core_name: core name of the multDoubleLinear node to be created.

    Returns:
        (pm.nt.Attribute): multiplication result attribute
    """
    mdl = create_node(MayaDgType.MULT_DOUBLE_LINEAR, core_name)
    for input_obj, mdl_input in ((input_1, f"{mdl}.input1"),
                                 (input_2, f"{mdl}.input2")):
        if isinstance(input_obj, str):
            # Assume it's an attribute and connect it.
            cmds.connectAttr(input_obj, mdl_input)
        else:
            # Assume it's a value and set it.
            cmds.setAttr(mdl_input, input_obj)
    return f"{mdl}.output"
