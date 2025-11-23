# Standard Libraries
import os
from collections import OrderedDict

# Maya
from maya import cmds, mel

# Pymel
import pymel.core as pm

# Core - Utils
from smks_core.src.smks_utils.files import write_json_file
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.python import check_type

# Core - Maya
from smks_core.src.maya.decorators import undoable

# Local Relative Imports
from .attributes.lock import lock_attributes
from .builder import create_node
from .dag.shapes.nurbs import get_curve_scripts
from .dg.enums import MayaDgType
from .xforms.enums import MayaXform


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


def ensure_name_is_dry(dry_node_name: str):
    """
    Use this function to ensure that a given name does not exist in Maya.
    Args:
        dry_node_name: Name string to ensure is dry

    Raises:
        NameError: If a node exist with this name.
    """
    check_type(dry_node_name, str, 'dry_node_name')
    existing_nodes = cmds.ls(dry_node_name)
    if existing_nodes:
        raise NameError(f'Expected no existing node, got: '
                        f'{existing_nodes}')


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
