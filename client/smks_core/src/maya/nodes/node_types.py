from typing import Union, List

from maya import cmds

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.maya.nodes.xforms.enums import MayaXform


def get_maya_type(
        maya_node: str) -> Union[MayaXform, MayaShapeType, MayaDgType]:
    node_type = cmds.objectType(maya_node)
    for enum_type in (MayaXform, MayaShapeType, MayaDgType):
        try:
            return enum_type(node_type)
        except ValueError:
            pass
    raise TypeError(f'Unable to identify type from node: {maya_node}.')


def validate_single_shape_type(
        single_element: Union[str, MayaShapeType]) -> str:
    if isinstance(single_element, str):
        return single_element
    elif isinstance(single_element, MayaShapeType):
        return single_element.value


def validate_shape_type(
        input_value: Union[MayaShapeType, List[MayaShapeType]]) -> List[str]:
    LOGGER.info(f'input_value: {input_value}')
    valid_shape_type = []
    if isinstance(input_value, (list, tuple)):
        for sub_element in input_value:
            valid_shape_type.append(validate_single_shape_type(sub_element))
    elif isinstance(input_value, (str, MayaShapeType)):
        valid_shape_type.append(validate_single_shape_type(input_value))
    else:
        raise ValueError(f'shape type input_value: {input_value}')

    return valid_shape_type
