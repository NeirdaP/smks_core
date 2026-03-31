from maya import cmds

from pymel import core as pm
from pymel.core.nodetypes import Transform

# Core - Utils
from smks_core.src.smks_utils.colors import AxisColor
from smks_core.src.smks_utils.maths import Vector3


# Core - Maya
from smks_core.src.maya.core.nodes.dag.shapes.color_utils import (
    set_color_index)
from smks_core.src.maya.core.nodes.utils import set_color
from smks_core.src.maya.core.nodes.dag.shapes.enums import MayaShapeType

from smks_core.src.maya.core.nodes.dag.constants import DEFAULT_SCALE


# Core - Pymel
from smks_core.src.pymel.core.build_pymel_dag_node import BuiltPymelDagNode


# Local Relative Imports
from .dag_node_utils import create_shape


# region Public Functions
def create_axes_locator_shape(transform: Transform | str,
                              scale: Vector3=DEFAULT_SCALE,
                              dry: bool=False) -> BuiltPymelDagNode:
    """
    Create and parent a triple coloured locator shape to given transform
    Args:
        transform: transform that will be the parent of the new shapes.
        scale: scale value
        dry: Set to True to only return shape names without creating them.
        Defaults to False.

    Returns:
        new shapes
    """
    # color_dict = {'x': PrefColor.WARM_RED.value,
    #               'y': PrefColor.MODERN_GREEN.value,
    #               'z': PrefColor.COOL_BLUE.value}

    new_shapes = []
    for axis in 'xyz':
        if dry:
            transform_name = transform
        else:
            transform_name = transform.shortName()
        name = f'{transform_name}_{axis}'

        result = create_shape(shape_type=MayaShapeType.LOCATOR,
                              transform=transform, scale=scale,
                              name=name, dry=dry)
        new_axis_shapes = result.shapes
        if len(new_axis_shapes) > 1:
            raise IndexError(f'Expected only one new_axis_shape, got '
                             f'{len(new_axis_shapes)}.')
        new_shape = new_axis_shapes[0]

        if not dry:
            cmds.setAttr(f'{new_shape}.localScale', 0, 0, 0)
            cmds.setAttr(f'{new_shape}.localScale{axis.upper()}', 1)
            name_shape_name = f'{new_shape}'
            # color = color_dict.get(axis)
            color = AxisColor[axis.upper()].value
            set_color(name_shape_name, color)
        new_shapes.append(new_shape)

    result = BuiltPymelDagNode(transform=transform, shapes=new_shapes)
    return result
# endregion


# region Private Functions
def set_shape_name(shape, name):
    pm.rename(shape, name)


def set_shape_color(shape: str, color: int):
    if color:
        if isinstance(color, int):
            set_color_index(shape, color)
# endregion
