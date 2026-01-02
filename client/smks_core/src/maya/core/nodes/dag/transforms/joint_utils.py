from maya import cmds

from smks_core.src.smks_utils.linguistics import SideName
from .constants import LIMB_TYPE_LABELS


def get_joint_radius(joint_name: str) -> float:
    return cmds.getAttr(f'{joint_name}.radius')


def get_joint_side(joint_name: str) -> SideName:
    return cmds.getAttr(f"{joint_name}.side", asString=True)


def get_joint_type_index(type_name: str) -> int:
    """
    Return the most appropriate index for given type_name based on maya
    joint type label built in enum attribute
    Args:
        type_name: Pymonk limbs type (in lower snake case)

    Returns:
        index within range(30)
    """
    return LIMB_TYPE_LABELS.index('Other')
