from __future__ import annotations

# ─────────────────────────────────────────────────────────────
# Maya / DCC
from maya import cmds
from maya.api import OpenMaya

# ─────────────────────────────────────────────────────────────
# Core - Utils
from smks_core.src.smks_utils.colors import Color
from smks_core.src.smks_utils.logging import LOGGER, SPACE, get_
from smks_core.src.smks_utils.python import check_type
from smks_core.src.smks_utils.maths import AXES

# ─────────────────────────────────────────────────────────────
# Core - Exceptions
from smks_core.src.exceptions import NoShapeError, ReferencedShadingError

# ─────────────────────────────────────────────────────────────
# Core - Maya
from smks_core.src.maya.core.decorators import undoable
from smks_core.src.maya.naming_conventions import compute_shape_name

# ─────────────────────────────────────────────────────────────
# Local Relative Imports
from .attributes import (XFORM_ATTRIBUTES, lock_attributes,
                         connect_transform_attributes)
from .attributes.connection_utils import get_connections
from .attributes.constants import RO_ATTR
from .attributes.lock_utils import (ensure_attrs_are_unlocked,
                                    restore_attrs_lock_state)
from .attributes.validator_utils import is_connectable_attribute
from .create import get_shapes_from_transform
from .dag.transforms.enums import MayaXform
from .dag.hierarchy import add_null
from .dag.shapes.color_utils import (set_color_index, check_color_format)
from .dag.shapes.enums import MayaShapeType
from .dag.shapes.utils import get_transform_shapes
from .dag.transforms.utils import set_world_matrix
from .exceptions import MayaNodeTypeError
from .node_types import get_maya_type
from .selection_utils import get_selected_transforms
from .transform_utils import set_rotate_orders_display, get_world_matrix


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


def connect_items(item: str, controller: str, tolerance: float=0.0001):
    # Check if resetting item with a null is necessary-------------
    if not isinstance(tolerance, float):
        raise TypeError('Expected a tolerance of type float, got: {}'.format(
            type(tolerance)))
    reset_item = False
    for channel in 'trs':
        for axis in AXES:
            value = cmds.getAttr(f'{item}.{channel}{axis}')
            if not -tolerance <= value <= tolerance:
                reset_item = True
    if reset_item:
        add_null(item)
    connect_transform_attributes(controller, item, channels=["t", "r", "s"])


def get_shapes_from_node_type(node: str) -> list[str]:
    """
    Args:
        node: maya node to get shapes from.

    Returns:
        List of shape names

    Raises:
        MayaNodeTypeError: if node is neither a transform nor a shape.
        NoShapeError: if not shape target could be identified from node.
    """
    node_type = get_maya_type(node)

    if node_type in (MayaXform.TRANSFORM, MayaXform.JOINT):
        shapes = get_transform_shapes(node)
    elif node_type in MayaShapeType:
        shapes = [node]
    else:
        raise MayaNodeTypeError('Expected either a geometry transform or a '
                                f'shape, got: {node_type}.')

    if not shapes:
        raise NoShapeError(f'Expected shapes from node {node}, got: {shapes}')
    return shapes


def get_connected_constraints(transform: str):
    check_type(transform, str)
    incoming_constraints = cmds.listConnections(
            transform, s=True, d=False, type='constraint') or []
    return list(set(incoming_constraints))


def set_color(item: str, color: int | Color):
    color_targets = get_shapes_from_node_type(item)
    for target in color_targets:
        target_name = target
        if isinstance(color, int):
            set_color_index(target_name, color)
        elif isinstance(color, Color):
            set_color_rgb(target_name, color)
        else:
            raise ValueError('Expected either an int or a Color instance, '
                             f'got: {color} of type: {type(color)}')


def set_anim_color(item: str, color: Color):
    check_color_format(color)
    for shape in get_shapes_from_node_type(item):
        set_color_rgb(shape, color)


def set_transforms_shapes_color(transforms: list[str], color: Color):
    for transform in transforms:
        try:
            set_color(transform, color)
        except NoShapeError as e:
            LOGGER.warning(f"Could not set {transform=}'s color: {e}")


def set_shapes_color_on_selected_transforms(color):
    transforms = get_selected_transforms()
    for transform in transforms:
        set_color(transform, color)


def set_color_rgb(node: str, color: Color):
    cmds.setAttr(f'{node}.overrideEnabled', 1)
    cmds.setAttr(f'{node}.overrideRGBColors', True)
    cmds.setAttr(f'{node}.overrideColorRGB', *color.as_float)


def is_referenced(maya_node: str) -> bool:
    """

    Args:
        maya_node: name of an existing maya node.

    Returns:
        True if maya_node is referenced or False if not.

    """
    maya_nodes = cmds.ls(maya_node)
    assert len(maya_nodes) == 1, (f'More than one maya node matches name:'
                                  f' {maya_node}.')

    msl = OpenMaya.MSelectionList()
    msl.add(maya_node)
    obj = msl.getDependNode(0)
    mfn = OpenMaya.MFnDependencyNode(obj)
    return mfn.isFromReferencedFile


def unparent_referenced_relatives(item) -> list:
    """
    Un-parent any referenced relative of item. Referenced nodes prevent their
    parent to be deleted which compromises the autorig rebuild function.
    Args:
        item:

    Returns:
        amount of referenced relatives un-parented.

    """
    relatives = cmds.listRelatives(item, children=True, fullPath=True)
    referenced_relatives = []
    if relatives:
        for relative in relatives:
            if is_referenced(relative):
                LOGGER.warning(f'Un-parenting referenced item {relative}, '
                               f'from {item}.')
                referenced_relatives += cmds.parent(relative, world=True)
    return referenced_relatives


def set_item_display_type(
        item, value, ignore_disabled=True, force=False,
        ignore_connected=False):
    if '.' in item:
        raise RuntimeError('Given item cannot be an attribute.')
    enabled_attr = f'{item}.overrideEnabled'
    display_type_attr = f'{item}.overrideDisplayType'

    # Unlock if required
    attr_lock_states = {}
    if force:
        attr_lock_states = ensure_attrs_are_unlocked([enabled_attr,
                                                      display_type_attr])

    cmds.setAttr(enabled_attr, True)
    # if not cmds.getAttr(enabled_attr) and force:  # not sure it is relevant
    #     cmds.setAttr(enabled_attr, True)

    if ignore_disabled:
        LOGGER.warning(f'{display_type_attr} has .overrideEnabled attribute '
                       f'off and is ignored. Use ignore_disabled=False to set '
                       f'override display type anyway.')
        return

    try:
        cmds.setAttr(display_type_attr, value)
    except Exception:
        if ignore_connected:
            pass
        else:
            raise

    # Relock if necessary
    restore_attrs_lock_state(attr_lock_states)


def get_items_with_display_type():
    display_type_attrs = cmds.ls('*.overrideDisplayType')
    items = []
    for full_attr in display_type_attrs:
        item, attr = full_attr.split('.')
        if attr != 'overrideDisplayType':
            raise RuntimeError(f'Unexpected attribute name: {attr}')
        items.append(item)
    return items


def reset_items_display_type(search=2, replace=0, ignore_disabled=True):
    items = get_items_with_display_type()
    reset_items = []
    for item in items:
        attr = f'{item}.overrideDisplayType'
        if cmds.getAttr(attr) == search:
            set_item_display_type(item, replace,
                                  ignore_disabled=ignore_disabled)
            reset_items.append(item)
    return reset_items


def delete_object_from_pattern(prefix: str, suffix: str):
    """
    Delete every item that matches the given pattern
    Args:
        prefix:
        suffix:

    Returns:

    """
    logger = LOGGER.getLogger("smks_core.maya")

    pattern = f'{prefix}*{suffix}'

    logger.info(f"Searching for items from pattern: \"{pattern}\"...")
    items_from_pattern = cmds.ls(pattern)

    if not items_from_pattern:
        logger.warning(f"{SPACE}No item could be found from pattern "
                       f"'{pattern}'")
        return 0

    amount = len(items_from_pattern)
    logger.info(f"{SPACE}Found {amount} objects to delete:")
    for item in items_from_pattern:
        logger.info(f'{get_(2)}- {item}')
    logger.info(f'{SPACE}Deleting objects...')
    cmds.delete(items_from_pattern)
    logger.info(f"{SPACE}Deleted {amount} objects from pattern '{pattern}'.")
    return


def lock_object_from_pattern(name_pattern: str):
    """
    lock every transform named '*_null' in the current scene
    Args:
        name_pattern:
    """
    logger = LOGGER.getLogger("smks_core.maya")

    objects_to_lock = cmds.ls(name_pattern, sn=True)

    if not objects_to_lock:
        logger.info(f"No item called '{name_pattern}' could be found, to be "
                    "locked, in the scene.")
        return

    for null in objects_to_lock:
        for attribute in XFORM_ATTRIBUTES:
            null_attribute = '.'.join(null, attribute)
            cmds.setAttr(null_attribute, lock=True)
    logger.info(f"Successfully locked every item from pattern "
                f"'{name_pattern}' in the scene.")


def conform_shape_names(transform: str, shapes: list[str]=None):
    """
    Ensure that a transform's shapes have consistent names and numbering.
    Args:
        transform:
        shapes:

    Returns:

    """
    if not shapes:
        shapes = get_shapes_from_transform(transform)

    if not shapes:
        LOGGER.warning(f"{transform=} has no shapes.")
        return

    multiple_shapes = len(shapes) > 1
    for i, shape in enumerate(shapes):
        increment = f"{i + 1}" if multiple_shapes else ""
        shape_name = compute_shape_name(f"{transform}{increment}")
        cmds.rename(shape, shape_name)


def _check_shapes(shapes: list[str]):
    """
    Prevent the assignation of a dead referenced shader
    Args:
        shapes: list of shape names

    Raises:
        ReferencedShadingError: if any shape is connected to a reference node.
    """
    for shape in shapes:
        for connection in get_connections(f'{shape}.instObjGroups'):
            LOGGER.info(f'{get_(1)}- {connection} ('
                        f'{cmds.objectType(connection)})')
            if cmds.objectType(connection) == 'reference':
                LOGGER.info(shape)
                raise ReferencedShadingError(
                        f'shape "{shape}" is connected to a referenced '
                        f'shader that seem to no longer exist.\nPlease remove '
                        f'"failed connectAttr" reference edits concerning '
                        f'that shape from the Reference Editor.',
                        reference=connection, shape=shape)
