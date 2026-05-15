# Maya
import traceback

from maya import cmds

# Pymel
from pymel import core as pm
from pymel.core.nodetypes import Transform

# Core - Smks Utils
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.maths import AXES
from smks_core.src.smks_utils.python import check_type
from ..attributes.utils import set_attribute

# Core - Maya
from ...decorators import undoable
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.naming_conventions.maya_naming_convention import (
    MayaNamingConvention)
from smks_core.src.maya.core.nodes.naming.utils import resolve_name
from smks_core.src.maya.core.nodes.rigging_enums import RigDagType
from smks_core.src.maya.core.nodes.xforms.utils import (set_world_matrix,
                                                        get_world_matrix)

# Local Imports
from .transforms.enums import MayaXform
from .exceptions import MoreThanOneParentError


def get_parent(dag_node: str) -> str | None:
    """Return given item's parent in maya hierarchy."""
    relatives = cmds.listRelatives(dag_node, parent=True)
    if relatives:
        if len(relatives) == 1:
            return relatives[0]
        raise MoreThanOneParentError(f'Expected only 1 parent, got: '
                                     f'{relatives}')
    else:
        return None


def get_all_ancestors(node) -> list[str] | None:
    """
    
    Args:
        node: 

    Returns:
        List of ancestors
    """
    parent = get_parent(node)
    if parent is None:
        return []
    return [parent].extend(get_all_ancestors(parent))


def parent_dag_nodes(child: str, parent: str):
    """

    Args:
        child:
        parent:

    Returns:

    """
    check_type(child, str, 'item')
    check_type(parent, str, 'parent')

    try:
        cmds.parent(child, parent)
    except Exception as e:
        traceback.print_exc()
        LOGGER.error(f'Unable to parent {child} to {parent}: {e}')
        raise

    for attr in ('r', 'jo'):
        full_attr = f'{child}.{attr}'
        if not cmds.objExists(full_attr):
            continue
        LOGGER.info(f'Resetting {full_attr} attribute...')
        for axis in AXES:
            try:
                set_attribute(child, f"{attr}{axis}", 0)
            except Exception as e:
                traceback.print_exc()
                raise


def parent_maya_nodes(child: str, parent: str):
    """parent given child to given parent en return new child name."""
    return cmds.parent(child, parent)[0]


def get_hierarchy_depth(transform: str) -> int:
    """
    Get the depth of a transform in the hierarchy by counting how many
    ancestors it has.
    The root node will have a depth of 0.
    """
    depth = 0
    while cmds.listRelatives(transform, fullPath=True, parent=True):
        transform = cmds.listRelatives(transform, fullPath=True,
                                       parent=True)[0]
        depth += 1
    return depth


def get_best_parent(item, last_item, items, last_controller):
    LOGGER.info('Getting best parent for ')
    item_parent = item.getParent()
    if last_controller and item_parent == last_item:
        parent = last_controller
    elif item_parent not in items:
        parent = item_parent
    elif item_parent is None:
        parent = None
    else:
        raise NameError(f'Expected parent, got: {item_parent}.')
        # raise NameError(f'Unable to define proper parent for {item}')
    return parent





def get_controller_parent(item, controller_parents, parent, reparent):
    if reparent:
        item_parent = item.getParent()
        if item_parent:
            return controller_parents.get(item_parent.name())
        if not parent:
            return item_parent
    return None


def add_null(
        item, extra_part: str=None, ignore_connected_attrs: bool=False,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION) \
        -> Transform:
    """
    Add a null as a parent of the given item.
    Args:
        item:
        naming_convention:
        extra_part:
        ignore_connected_attrs: set to true if you want to ignore attributes
        sans cannot be reset (locked or connected attributes) during the
        function.

    Returns:

    """
    valid_types = (pm.nt.Transform, pm.nt.Joint)
    if type(item) not in valid_types:
        raise TypeError(f"Expected item of type "
                        f"{[_.__name__ for _ in valid_types]}, "
                        f"got '{type(item)}'.")
    valid_types = (pm.nt.Transform, pm.nt.Joint)
    if type(item) not in valid_types:
        raise RuntimeError(f'Expected item of type {valid_types}, got '
                           f'{type(item)}.')

    # Get null_name -----------------------------------------------------------
    # core_name = naming.resolve_name(item.nodeName())
    core_name = naming_convention.get_core_name(item.nodeName())
    type_part = naming_convention.get_type_part(item.nodeName())

    smart_extra_part = '_'.join([_f for _f in [extra_part, type_part] if _f])

    null_name = naming_convention.compute_name(
        core_name, RigDagType.NULL,
        side=naming_convention.get_side_from_name(item.nodeName()),
        # side=None,
        extra_part=smart_extra_part)
    null_name = resolve_name(null_name)
    # -------------------------------------------------------------------------

    # Create null -------------------------------------------------------------
    new_null = pm.createNode(MayaXform.TRANSFORM.value, n=null_name)
    set_world_matrix(str(new_null), get_world_matrix(str(item)))
    if item.getParent():
        pm.parent(new_null, item.getParent(), absolute=True)
    pm.parent(item, new_null)

    item_type = MayaXform(item.type())
    if item_type is MayaXform.JOINT:
        for channel in ('r', 'jo'):
            for axis in AXES:
                attr = pm.PyNode(f'{item}.{channel}{axis}')
                try:
                    attr.set(0)
                except RuntimeError:
                    if not ignore_connected_attrs:
                        raise
    return new_null


@undoable
def add_nulls(items, *args, **kwargs):
    """Add nulls as parent of each given items."""
    return [add_null(item, *args, **kwargs) for item in items]


def get_full_hierarchy(root_joint):
    """Return full hierarchy."""
    reversed_relatives = cmds.listRelatives(root_joint, ad=True)
    relatives = list(reversed(reversed_relatives))
    relatives.insert(0, root_joint)
    return relatives



def get_transforms_recursive(items, maya_type='transform'):
    assert isinstance(items, tuple), ('Expected an iterable of type tuple, '
                                      f'got: {items} of type {type(items)}.')
    for item in items:
        if pm.objExists(item) == 0:
            raise NameError(f"Item '{item}' doesn't exist.")
    items_recursive = list(items)
    items_recursive += pm.listRelatives(items_recursive, ad=True,
                                        type=maya_type)
    return items_recursive


def check_root_joint(joint):
    object_type = cmds.objectType(joint)
    message = None
    if not object_type == 'joint':
        message = (
            "Given item '{}' ('{}') is not a joint".format(joint, object_type))
        return message
    parents = cmds.listRelatives(joint, p=True, type='joint')
    if parents:
        message = (
            "Givent joint has a joint parent ('{}') and is probably not a root"
            ".".format(parents[0]))
    return message


def ensure_node_is_parented(dag_node: str, expected_parent_transform: str):
    current_parent = get_parent(dag_node)
    if current_parent != expected_parent_transform:
        LOGGER.warning(f"{expected_parent_transform=}, got: {current_parent=}")
        LOGGER.warning(f"Parenting {dag_node} to {expected_parent_transform}")
        parent_maya_nodes(dag_node, expected_parent_transform)
