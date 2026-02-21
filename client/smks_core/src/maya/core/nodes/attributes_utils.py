from maya import cmds

from smks_core.src.maya.core.nodes.attributes.connection_utils import \
    connect_attributes
from smks_core.src.maya.core.nodes.attributes.utils import set_attribute

from smks_core.src.maya.core.nodes.builder_utils import create_node
from smks_core.src.maya.core.nodes.dg import MayaDgType
from smks_core.src.smks_utils.maths import Vector3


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


def get_blend_matrix_attr(transform_a: str, transform_b: str,
                          core_name: str) -> str:
    """
    Args:
        transform_a:
        transform_b:
        core_name:

    Returns:

    """
    bm = create_node(MayaDgType.BLEND_MATRIX, core_name)
    set_attribute(bm, "envelope", 0.5)  # set to average
    connect_attributes(f"{transform_a}.worldMatrix[0]", f"{bm}.inputMatrix")
    connect_attributes(f"{transform_b}.worldMatrix[0]",
                       f"{bm}.target[0].targetMatrix")
    return f"{bm}.outputMatrix"


def get_vector3_scale_from_joint_radius(joint) -> Vector3:
    radius = cmds.getAttr(f"{joint}.radius")
    return Vector3(*(radius,) * 3)
