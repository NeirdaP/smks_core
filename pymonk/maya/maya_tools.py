from typing import List, OrderedDict

from maya import cmds

from smks_core.maya.nodes.xforms.cmds import set_world_matrix


def restore_guides_placement(guide_names: List[str], matrix_dict: OrderedDict):
    for guide_name in guide_names:
        matrix = matrix_dict.get(guide_name)
        if matrix:
            set_world_matrix(guide_name, matrix)


def restore_guide_joints_radius(guide_joints: List[str], matrix_dict:
                                                      OrderedDict):
    for joint_name in guide_joints:
        radius = matrix_dict.get(joint_name)
        if radius:
            cmds.setAttr(f'{joint_name}.radius', radius)
