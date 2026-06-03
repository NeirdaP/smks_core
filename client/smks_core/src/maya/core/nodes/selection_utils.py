from __future__ import annotations

# Maya
from maya import cmds
import maya.api.OpenMaya as om

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.python import measure_elapsed_time

# Core - Maya
from smks_core.src.maya.maya_exceptions import (
    SelectionOrderTrackingNotActiveError)

# Local Relative Imports
from .dag.shapes.component_utils import get_suffix_from_api_type
from .dag.shapes.constants import TYPED_SHAPE_TYPES
from .dag.shapes.enums import MayaShapeType
from .dag.transforms.enums import MayaXform
from .enums import MayaNode
from .node_types import normalize_types


# region Public Functions
def activate_selection_order_tracking():
    cmds.selectPref(trackSelectionOrder=True)


def get_selected_transforms(ordered_selection: bool=False) -> list[str]:
    """
    Get Selected Transforms.

    Return every transform that is selected or associated with selected
    items such as components
    Return strictly selected transforms if from_components is set to False.
    """
    if ordered_selection:
        try:
            _check_selection_order_is_tracked()
        except SelectionOrderTrackingNotActiveError as e:
            LOGGER.error(str(e))
            activate_selection_order_tracking()
            LOGGER.info('Please re-select now that the selection order is '
                        'tracked.')
            cmds.ls(fullPath=True, clear=True)
            raise
        kwargs = {'orderedSelection': True}
    else:
        kwargs = {'sl': True}
    return cmds.ls(type=MayaXform.TRANSFORM.value, long=True, **kwargs)


def compute_valid_single_item_type(item_type: str | MayaNode):
    if isinstance(item_type, MayaNode):
        return item_type.value
    else:
        return item_type


def compute_valid_item_type(
        item_type: str | list[str] | MayaNode | list[MayaNode]) -> list[str]:
    valid_item_type = []
    if isinstance(item_type, list):
        for _ in item_type:
            valid_item_type.append(compute_valid_single_item_type(_))
    elif isinstance(item_type, (str, MayaNode)):
        valid_item_type.append(compute_valid_single_item_type(item_type))
    return valid_item_type


def clear_selection():
    cmds.select(clear=True)


@measure_elapsed_time
def get_selected_transforms_of_shape_type(
        shape_type: MayaShapeType,
        ordered_selection: bool=False) -> list[str]:
    """Return Selected Items of Shape Type."""

    # shape_type = validate_shape_type(shape_type)
    shape_type = normalize_types(shape_type)
    LOGGER.info(f'shape_type: {shape_type}')
    selected_items = get_selected_transforms(
            ordered_selection=ordered_selection)
    LOGGER.info(f'selected_items: {selected_items}')

    transforms = []
    for item in selected_items:
        shapes = cmds.listRelatives(item, shapes=True, typ=shape_type,
                                    fullPath=True)
        if shapes and item not in transforms:
            transforms.append(item)
    LOGGER.info(f'transforms: {transforms}')
    return transforms


def get_selected_deformables(ordered_selection=False) -> list:
    """Return Selected deformables."""
    # deformables = []
    # for _ in TYPED_SHAPE_TYPES:
    #     LOGGER.info(f'_: {_}')
    #     items = get_selected_items_of_shape_type(
    #             _, ordered_selection=ordered_selection)
    #     deformables.extend(items)
    # return deformables
    return get_selected_transforms_of_shape_type(
            TYPED_SHAPE_TYPES, ordered_selection=ordered_selection)


# def get_selected_nodes(item_type: str | list[str],
#                        ordered_selection: bool=False) -> list[str]:
#     """
#     Get Selected nodes or components.
#
#     Return every transform that is selected or associated with selected
#     items such as components
#     Return strictly selected transforms if from_components is set to False.
#     """
#     if ordered_selection:
#         try:
#             _check_selection_order_is_tracked()
#         except SelectionOrderTrackingNotActiveError as e:
#             LOGGER.error(str(e))
#             activate_selection_order_tracking()
#             LOGGER.info('Please re-select now that the selection order is '
#                         'tracked.')
#             cmds.ls(clear=True)
#             raise
#         kwargs = {'orderedSelection': True}
#     else:
#         kwargs = {'sl': True}
#     item_type = compute_valid_item_type(item_type)
#     return cmds.ls(type=item_type, **kwargs)

@measure_elapsed_time
def get_selected_items(item_type: str | MayaNode | list[str | MayaNode],
                       ordered_selection: bool = False) -> list[str]:

    valid_types = set(normalize_types(item_type))

    sel = om.MGlobal.getActiveSelectionList(
        orderedSelectionIfAvailable=ordered_selection)

    result = []
    it = om.MItSelectionList(sel)

    while not it.isDone():
        try:
            dag_path, component = it.getComponent()
            node = dag_path.node()
            type_name = om.MFnDependencyNode(node).typeName

            if type_name in valid_types:
                # COMPONENT SELECTION
                if not component.isNull():

                    comp_fn = om.MFnSingleIndexedComponent(component)
                    indices = comp_fn.getElements()

                    partial_name = dag_path.partialPathName()

                    suffix = get_suffix_from_api_type(component.apiType())

                    if suffix:
                        for i in indices:
                            result.append(f"{partial_name}.{suffix}[{i}]")

                # OBJECT SELECTION
                else:
                    result.append(dag_path.fullPathName())

        except RuntimeError:
            # Non-DAG node
            dep = it.getDependNode()
            type_name = om.MFnDependencyNode(dep).typeName

            if type_name in valid_types:
                result.append(om.MFnDependencyNode(dep).name())
        it.next()

    return result

def select_nodes(nodes: list[str] | None = None, replace: bool=True):
    if not nodes or nodes is None:
        cmds.select(cl=True, replace=replace)
    else:
        cmds.select(*nodes, replace=replace)
# endregion


# region Private Functions
def _check_selection_order_is_tracked():
    selection_tracking = cmds.selectPref(q=True, trackSelectionOrder=True)
    LOGGER.info(f'selection_tracking: {selection_tracking}')
    if not selection_tracking:
        raise SelectionOrderTrackingNotActiveError('Selection order tracking '
                                                   'is not active which might '
                                                   'cause issue with certain '
                                                   'selection order related '
                                                   'functionalities.')
# endregion
