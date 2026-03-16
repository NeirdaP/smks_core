from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.linguistics import SideName
from smks_core.src.smks_utils.logging import LOGGER, SPACE

# Local Imports
from .enums import JointDisplayModes, LimbType


def get_joint_radius(joint_name: str) -> float:
    return cmds.getAttr(f'{joint_name}.radius')


def get_joint_side(joint_name: str) -> SideName:
    return cmds.getAttr(f"{joint_name}.side", asString=True)


def get_joint_type_index(type_name: str) -> int:
    """
    Return the most appropriate index for given type_name based on maya
    joint type label built in enum attribute
    Args:
        type_name: joint type (case-insensitive)

    Returns:
        index within range(30)
    """
    return LimbType[type_name.upper()].value


def set_joint_draw_style(joint: str, draw_style: JointDisplayModes):
    cmds.setAttr(f"{joint}.drawStyle", draw_style.value)


def mimic_skeleton(old, new):
    """Mimic HIK skeleton from an old character to a new character."""
    # old = 'ace'
    # new = 'ref'

    new_joints = cmds.ls(cmds.listConnections(new, p=False), type='joint')
    missing_old_joints = []
    for new_jnt in new_joints:
        LOGGER.info(f'{SPACE}- {new_jnt}')

        old_jnt = new_jnt.replace(new, old)
        LOGGER.info(f'{SPACE}- {old_jnt}')

        LOGGER.info(f'{new_jnt}, {old_jnt}')

        if cmds.objExists(old_jnt):
            for attr in ('t', 'r', 's', 'jo'):
                values = cmds.getAttr(f'{old_jnt}.{attr}')[0]
                LOGGER.info(f'values: {values}')
                cmds.setAttr(f'{new_jnt}.{attr}', *values)
        else:
            LOGGER.info(f'{SPACE}old_jnt {old_jnt} is missing.')
            missing_old_joints.append(old_jnt)

    if missing_old_joints:
        LOGGER.info(f"{len(missing_old_joints)} old joints are missing:")
        for jnt in missing_old_joints:
            LOGGER.info(f"{SPACE}- {jnt}")
