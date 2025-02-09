from typing import List, OrderedDict

from maya import cmds


def restore_guide_joints_radius(guide_joints: List[str], matrix_dict:
                                                      OrderedDict):
    for joint_name in guide_joints:
        radius = matrix_dict.get(joint_name)
        if radius:
            cmds.setAttr(f'{joint_name}.radius', radius)
