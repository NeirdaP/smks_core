import maya.cmds as mc


def substitute(output_geometry, new_input_shape):

    mc.substituteGeometry(output_geometry, new_input_shape)
    return
