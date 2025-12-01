from typing import List

from maya import cmds

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.maya_exceptions import (
    SelectionOrderTrackingNotActiveError)
from smks_core.src.maya.core.nodes.dag.shapes.constants import TYPED_SHAPE_TYPES
from smks_core.src.maya.core.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.core.nodes.node_types import validate_shape_type
from smks_core.src.maya.core.nodes.xforms.enums import MayaXform


# regin Public Functions
def clear_selection():
    cmds.select(clear=True)


def get_selected_transforms(ordered_selection: bool=False) -> List[str]:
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
            cmds.ls(clear=True)
            raise
        kwargs = {'orderedSelection': True}
    else:
        kwargs = {'sl': True}
    return cmds.ls(type=MayaXform.TRANSFORM.value, **kwargs)


def get_selected_items_of_shape_type(
        shape_type: MayaShapeType,
        ordered_selection: bool=False) -> List[str]:
    """Return Selected Items of Shape Type."""

    shape_type = validate_shape_type(shape_type)
    LOGGER.info(f'shape_type: {shape_type}')
    selected_items = get_selected_transforms(
            ordered_selection=ordered_selection)
    LOGGER.info(f'selected_items: {selected_items}')

    transforms = []
    for item in selected_items:
        shapes = cmds.listRelatives(item, shapes=True, typ=shape_type)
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
    return get_selected_items_of_shape_type(
            TYPED_SHAPE_TYPES, ordered_selection=ordered_selection)


def get_selected_joints() -> List[str]:
    """Return selected items of type joint."""
    return cmds.ls(sl=True, type=MayaXform.JOINT.value)


def activate_selection_order_tracking():
    cmds.selectPref(trackSelectionOrder=True)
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
