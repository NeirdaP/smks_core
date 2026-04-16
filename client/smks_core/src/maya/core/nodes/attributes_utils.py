from __future__ import annotations

# Maya
from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.maths import Vector3

# Core - Maya
from smks_core.src.maya.core.nodes.builder_utils import create_node
from smks_core.src.maya.core.nodes.dg import MayaDgType


def get_mult_double_attr(input_1: float | int | str,
                         input_2: float | int | str,
                         core_name: str) -> str:
    """
    Create a multDoubleLinear node to get the result of a multiplication
    between given attributes attr_1 and attr_2 and return the output attr.
    Args:
        input_1: can either be a value or an attribute.
        input_2: can either be a value or an attribute.
        core_name: core name of the multDoubleLinear node to be created.

    Returns:
        (pm.nt.Attribute): multiplication result attribute
    """
    mdl = create_node(MayaDgType.MULT_DOUBLE_LINEAR, core_name)
    for input_obj, mdl_input in ((input_1, f"{mdl}.input1"),
                                 (input_2, f"{mdl}.input2")):
        if isinstance(input_obj, str):
            # Assume it's an attribute and connect it.
            cmds.connectAttr(input_obj, mdl_input)
        else:
            # Assume it's a value and set it.
            cmds.setAttr(mdl_input, input_obj)
    return f"{mdl}.output"


def get_vector3_scale_from_joint_radius(joint: str) -> Vector3:
    radius = cmds.getAttr(f"{joint}.radius")
    return Vector3(*(radius,) * 3)
