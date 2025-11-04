# Standard Libraries
import copy
import os
from collections import OrderedDict
from typing import List, Dict, Any

# Maya
from maya import cmds, mel

# Pymel
import pymel.core as pm

# Core - Logging
from smks_core.src.smks_utils.files import write_json_file, get_json_content
from smks_core.src.smks_utils.logging.utils import get_
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya
from smks_core.src.maya.constants import DEFAULT_SIZE
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.display import set_items_display_type

from smks_core.src.maya.pymel_scene import (get_selected_items, select_items,
                                            get_selected_curves,
                                            get_selected_joints,
                                            get_selected_transforms)

# Core - Maths
from smks_core.src.smks_utils.maths import Vector3, get_scaled_positions
from smks_core.src.smks_utils.python import check_type


# Local Relative Imports
from .attributes.lock import lock_attributes
from .builder import create_node
from .attributes.set.pymel import (
    show_items_joint_orient, set_items_rotate_order_for_anim)
from .create import dag_node, set_lib_curve_direction
from .dag.shapes.enums import MayaShapeType
from .dag.shapes.get.cmds import get_shape_color
from .dag.shapes.get.pymel import (
    get_atomic_components, get_ring_centers, get_shapes,
    get_shape_atomic_components)
from .dag.shapes.nurbs import get_curve_scripts
from .dag.shapes.set.pymel import (set_shape_scale, parent_shape,
                                   set_shape_nice_name, set_shape_color)
from .dag.shapes.utils import scale_shapes, get_shape_scale
from .dg.enums import MayaDgType
from .naming.homonyms import check_homonyms
from .xforms.enums import MayaXform
from .xforms.local_rotation_axes import (show_items_local_axes,
                                         hide_items_local_axes)
from .xforms.pymel import get_pivots_size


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


def ensure_nodes_are_unlocked(nodes: List[str]) -> Dict[str, bool]:
    node_lock_states = OrderedDict()
    for node in nodes:
        check_type(node, str)
        node_lock_states[node] = ensure_node_is_unlocked(node)
    return node_lock_states


def restore_node_lock_states(node_lock_states: Dict[str, bool]):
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


def set_shapes_scale_on_selected_items(scale: Vector3):
    selected_items = get_selected_items()
    for item in selected_items:
        scale_shapes(item, scale=scale)
    select_items(selected_items)


def select_cvs():
    """Select CVs."""
    selected_items = get_selected_items()
    atomic_components = get_atomic_components(selected_items)
    select_items(atomic_components)


def export_shape_data_from_selection(destination_file_path,
                                     progress_callback) -> bool:
    """Export Shape data from selected items."""
    result = export_curve_scripts(
            items=get_selected_curves(),
            destination_file_path=destination_file_path,
            progress_callback=progress_callback)
    if result:
        return True


def import_shape_data_from_selection(source_file_path,
                                     progress_callback) -> bool:
    """Export Shape data from selected items."""
    result = import_curve_scripts(items=get_selected_curves(),
                                  source_file_path=source_file_path,
                                  progress_callback=progress_callback)
    if result:
        return True


def show_jo_on_selected_joints():
    """Display Joint Orient Attributes."""
    show_items_joint_orient(get_selected_joints(), True)


def hide_jo_on_selected_joints():
    """Hide Joint Orient Attributes."""
    show_items_joint_orient(get_selected_joints(), False)


def show_laxis_on_selected_transform():
    """Display Selected Items' Local Rotation Axes."""
    show_items_local_axes(get_selected_transforms())


def hide_laxis_on_selected_transforms():
    """Hide Selected Items' Local Rotation Axes."""
    hide_items_local_axes(get_selected_transforms())


def show_ro_on_selected_transforms():
    """
    Set Selected Items' Rotation Order attribute to Visible in the
    ChannelBox and Non-Keyable.
    """
    set_items_rotate_order_for_anim(get_selected_transforms())


def set_normal_display_on_selected_transform():
    """Set normal display."""
    set_items_display_type(get_selected_transforms(), force=True,
                           ignore_disabled=False, value=0)


def set_template_display_on_selected_transform():
    """Set template display."""
    set_items_display_type(get_selected_transforms(), force=True,
                           ignore_disabled=False, value=1)


def set_reference_display_on_selected_transform():
    """Set reference display."""
    set_items_display_type(get_selected_transforms(), force=True,
                           ignore_disabled=False, value=2)


def create_curve():
    """Create Curve."""
    get_ring_centers(c=1, j=0)


def create_joints():
    """Create Joints."""
    get_ring_centers(c=0, j=1)


def create_both():
    """Create Both."""
    get_ring_centers(c=1, j=1)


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


@undoable
def import_curve_scripts(items, source_file_path=None, progress_callback=None):
    """Import curve scripts."""
    # Verify that source_file_path is not empty
    if not source_file_path:
        raise RuntimeError("Given path is empty.")

    # Check if source_file_path exists
    if not os.path.isfile(source_file_path):
        raise RuntimeError("source_file_path '{}' doesn't exist.".format(
            source_file_path))

    shape_data = get_json_content(source_file_path)
    # pprint.pprint(shape_data)
    found_shape_data = 0
    for item in items:
        # item_short_name = item.split('|')[-1]
        shape_dicts = shape_data.get(item.nodeName(), None)
        LOGGER.info('shape_dicts: {}'.format(shape_dicts))
        if shape_dicts:
            found_shape_data += 1
            # shape_amount = len(shape_dicts)
            ref_shape_item = build_curve(
                curve_script={item: shape_dicts},
                direction=(0, 0, 0),
                name=item,
                suffix='import#')

            LOGGER.debug('ref_shape_item: {}'.format(ref_shape_item))
            add_nurbs_shape_to_item(item, ref_shape_item, replace_shape=True,
                                    scale=(1, 1, 1), smart_resize=False)

            LOGGER.debug(f"Deleting ref_shape_item '{ref_shape_item}'...")
            pm.delete(ref_shape_item)
        else:
            LOGGER.debug('{}Unable to find item: {}'.format(SPACE, item))

    LOGGER.debug(
        'Found {}/{} shape data.'.format(found_shape_data, len(items)))


@undoable
def build_curve(curve_script: Dict[str, List[Dict[str, Any]]],
                direction=(0, 1, 0), scale=(1, 1, 1), name=None, suffix=None):
    """Build curve."""
    assert curve_script, f"Expected a curve_script, got: {curve_script}."

    if name is None:
        name = ''

    if suffix is None:
        suffix = 'scripted#'

    root_transform = None

    for item_name, shape_dicts in curve_script.items():
        assert isinstance(shape_dicts, list), ('Expected shape_dicts list, '
                                               f'got: {shape_dicts}')

        if not shape_dicts:
            continue

        # Create Root Transform
        root_name = str(item_name)
        if name:
            root_name = str(name)

        if suffix:
            root_name = f'{root_name}_{suffix}'
        root_transform = dag_node(root_name,
                                  transform_type=MayaXform.TRANSFORM)
        for _shape_dict in shape_dicts:

            fresh_dict = copy.deepcopy(_shape_dict)

            override_dict = {}
            for attr in ('overrideEnabled',
                         'overrideColor',
                         'overrideRGBColors',
                         'overrideColorRGB',
                         'lineWidth'):
                override_dict[attr] = fresh_dict.pop(attr, None)

            # Mirror --------------------------------------------------
            if scale != (1, 1, 1):
                positions =  fresh_dict['point']
                fresh_dict['point'] = get_scaled_positions(positions, scale)
            # -------------------------------------------------------------
            transform = pm.curve(**fresh_dict)
            if name:
                transform = pm.rename(transform, name)

            if direction != (0, 0, 0):
                set_lib_curve_direction(transform, direction)

            # Parent transform's shape(s) to root_transform
            shapes = transform.getShapes()
            if shapes:
                for shape in shapes:
                    LOGGER.info(f'- shape: {shape}')
                    for attr, value in override_dict.items():
                        pm.setAttr(f'{shape}.{attr}', value)
                pm.parent(shapes, root_transform, s=True, r=True)
                pm.delete(transform)

    return root_transform


@undoable
def add_nurbs_shape_to_item(item, ref_shape_item, replace_shape=False,
                            scale=(1, 1, 1), smart_resize=False,
                            line_width=None):
    """Add Shape To Item."""
    shapes = get_shapes(item)

    # Get previous color indexes and sizes --------------------------------
    color_indexes = []
    sizes = []
    if shapes:
        for shape in shapes:
            if not check_homonyms(f'{shape}'):
                raise RuntimeError('shape is not valid. Please check script '
                                   'editor.')

            color_index = get_shape_color(str(shape))
            if color_index not in color_indexes:
                color_indexes.append(color_index)

            if smart_resize:
                # Get shape size
                shape_components = get_shape_atomic_components(shape)
                sizes.append(get_pivots_size(shape_components))

        if replace_shape:
            pm.delete(shapes)

    if color_indexes:
        for _ in color_indexes:
            LOGGER.info(f'{get_(2)}- {_}')
    else:
        LOGGER.info('No color_indexes could be found from shapes.')

    size = DEFAULT_SIZE
    if sizes:
        size = max(sizes)
    else:
        LOGGER.debug('No sizes could be found from shapes.')
    # ---------------------------------------------------------------------

    # store line width ---------------------------------------------------
    line_widths = [shape.lineWidth.get() for shape in
                   ref_shape_item.getShapes(
                           type=MayaShapeType.NURBS_CURVE.value)]

    # Create ref_shapes ---------------------------------------------------

    ref_duplicate = pm.duplicate(ref_shape_item, rr=True, rc=True)[0]
    ref_shapes = get_shapes(ref_duplicate)
    ref_sizes = []
    for shape in ref_shapes:
        shape_components = get_shape_atomic_components(shape)
        ref_sizes.append(get_pivots_size(shape_components))

    ref_size = max(ref_sizes)

    if ref_size and size > ref_size:
        scale = get_shape_scale(size, ref_size, scale)

    # Parent ref_shapes ---------------------------------------------------
    for i, ref_shape in enumerate(ref_shapes):
        if scale != (1, 1, 1):
            set_shape_scale(ref_shape, scale)

        line_width = line_widths[i]
        ref_shape = parent_shape(ref_shape, item)
        ref_shape = set_shape_nice_name(ref_shape, item)
        if line_width is not None:
            ref_shape.lineWidth.set(line_width)

        if color_indexes:
            set_shape_color(ref_shape, i, color_indexes)

    pm.delete(ref_duplicate)


def get_all_anim_controllers_name() -> List[str]:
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
