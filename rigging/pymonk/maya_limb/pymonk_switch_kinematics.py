import pymel.core as pm
from smks_core.rigging.switch_kinematics import snap_item
from smks_core.rigging.switch_kinematics import set_value


def switch_kinematics():
    # get switch attr
    switch_attr =

    # defined mode (IK -> FK, FK -> IK)
    mode =

    # identify source/target couple (through custom attribute connexion?)
    source =
    target =

    # get worldspace matrix from source
    source_ws_matrix =

    # apply world space matrix to target
    pm.xform(target, ws=True, matrix=source_ws_matrix)
