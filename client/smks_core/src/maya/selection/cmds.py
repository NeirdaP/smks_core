from __future__ import annotations

# Maya
from maya import cmds


# Core - Utils
from smks_core.src.smks_utils.python import check_types


# Core - Maya
from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform
from smks_core.src.maya.core.nodes.enums import MayaNode
from smks_core.src.maya.core.nodes.type_utils import validate_maya_node_type
from smks_core.src.maya.core.nodes.dg import MayaDgType
from smks_core.src.maya.core.nodes.naming.utils import (
    get_replaced_items, get_pattern_from_name_parts)


def get_node_types_list(
        node_type_input: MayaDgType | list[MayaDgType] | tuple[MayaDgType]) \
        -> list[str]:
    """ Convenient way to turn a MayaNodeType enum into a str."""
    if isinstance(node_type_input, (tuple, list)):
        check_types(node_type_input, MayaDgType, 'maya_node_type')
        node_types_list = [_.value for _ in node_type_input]
    elif isinstance(node_type_input, MayaDgType):
        node_types_list = [node_type_input.value, ]
    else:
        raise TypeError(f'Expected node_type of type (MayaNodeType, list, '
                        f'tuple), got: {node_type_input} of type: '
                        f'{type(node_type_input)}')
    return [_.value for _ in node_types_list]


def get_maya_nodes(
        node_type_input: MayaDgType | list[MayaDgType] |
                         tuple[MayaDgType]=None) -> list[str]:
    node_types = get_node_types_list(node_type_input)
    return cmds.ls(type=node_types)


def get_related_transform(item: str) -> str:
    """
    Args:
        item:
    return either the transform or the shape (not suitable)
    """
    return item.partition('.')[0]


def get_related_transforms(items: list) -> list:
    return list({get_related_transform(_) for _ in items})


# def get_related_transforms():
#     selected_items = get_selected_items()
#     transforms = []
#     for item in selected_items:
#         transform = item.split('.')[0]
#         if transform not in transforms:
#             transforms.append(transform)
#
#     if not transforms:
#         raise RuntimeError('No transform selected')
#     return transforms


def select_replaced_items(items, search: str, replace: str):
    """Select Replaced Items."""
    valid_items_types = list, tuple
    if not isinstance(items, valid_items_types):
        raise TypeError(f'Expected items of type {valid_items_types}, '
                        f'got {type(items)}')
    if not items:
        print("items argument can not be empty!")

    if not search and not replace:
        print("Both search and replace are empty! select_replaced_items() "
               "aborted.")

    replaced_items = get_replaced_items(items, search, replace)
    cmds.select(replaced_items, r=True)


def get_controllers_from_namespaces_seq(ns_seq, anim_suffix='*_anim'):
    """Return controllers from namespace sequence."""
    body_controllers_pattern = get_pattern_from_name_parts(ns_seq, anim_suffix)
    controllers = cmds.ls(body_controllers_pattern)
    return controllers


def get_selection(long_name=True):
    selected_items = cmds.ls(selection=True, int=long_name)
    return selected_items


def get_selected_items_of_type(item_type: MayaNode,
                               ordered_selection=False) -> list[str]:
    """Return a list."""
    item_type = validate_maya_node_type(item_type)
    kwargs = {"selection": True}
    if ordered_selection:
        kwargs = {"orderedSelection": ordered_selection}
    return cmds.ls(type=item_type, **kwargs)


def get_selected_joints(ordered_selection=False) -> list[str]:
    """Return selected items of type joint."""
    return get_selected_items_of_type(MayaXform.JOINT,
                                      ordered_selection=ordered_selection)
