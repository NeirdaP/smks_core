# Maya
from maya import cmds
from pymel.core.nodetypes import Transform

# Pymel

from smks_core.src.exceptions import NoShapeError
from smks_core.src.smks_utils.colors import Color
# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER, SPACE
from smks_core.src.smks_utils.python import check_type
from smks_core.src.smks_utils.maths import AXES

# Core - Maya
from smks_core.src.maya.decorators import undoable

# Local Relative Imports
from .attributes import (XFORM_ATTRIBUTES, is_connectable_attribute,
                         lock_attributes, connect_transform_attributes)
from .dag.transforms.enums import MayaXform
from .dag.hierarchy import add_null
from .dag.shapes.color_utils import (set_color_index, check_color_format)
from .dag.shapes.enums import MayaShapeType
from .dag.shapes.utils import get_transform_shapes
from .exceptions import MayaNodeTypeError
from .lock_utils import ensure_nodes_are_unlocked, restore_node_lock_states
from .naming.homonyms import check_homonyms
from .node_types import get_maya_type
from .selection_utils import get_selected_transforms
from .xforms.utils import set_world_matrix, get_world_matrix
from .attributes.constants import RO_ATTR
from .transform_utils import set_rotate_orders_display
from ..decorators import ignore_selection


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
    connect_transform_attributes(controller, item, channels='trs')


def parent_locked_transforms(transforms: list[str]):
    cmds.select(clear=True)
    amount = len(transforms)
    if amount < 2:
        raise ValueError('Expected at least two transform nodes to parent, '
                         f'got {amount}: {transforms}')
    node_lock_states = ensure_nodes_are_unlocked(transforms)
    LOGGER.info(f"parenting {transforms=}...")

    input_amount = len(transforms)
    scene_nodes = cmds.ls(transforms)
    scene_amount = len(scene_nodes)
    if scene_amount > input_amount:
        raise ValueError(f"Expected {input_amount} nodes ({transforms}), got: "
                         f"{scene_amount} ({scene_nodes}).")
    cmds.parent(transforms)
    restore_node_lock_states(node_lock_states)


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
        LOGGER.info(f'target_name: {target_name}')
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
        cmds.setAttr(f'{shape}.overrideEnabled', 1)
        cmds.setAttr(f'{shape}.overrideRGBColors', True)
        cmds.setAttr(f'{shape}.overrideColorRGB', *color.as_float)


def set_color_on_transforms(transforms: list[Transform], color: Color):
    LOGGER.info(f'color: {color}')
    for item in transforms:
        try:
            set_color(item.name(long=True), color)
        except NoShapeError as e:
            LOGGER.warning(str(e))


def set_shapes_color_on_selected_transforms(color):
    transforms = get_selected_transforms()
    for transform in transforms:
        set_color(transform, color)


def set_color_rgb(item: str, color: Color):
    if not item:
        raise ValueError(f'Expected item, got: {item}')
    check_homonyms(item)
    check_type(color, Color, 'color')
    LOGGER.info(f'Setting color: {color} to item: {item}')
    cmds.setAttr(f'{item}.overrideEnabled', 1)
    cmds.setAttr(f'{item}.overrideRGBColors', True)
    cmds.setAttr(f'{item}.overrideColorRGB', *color.as_float)
