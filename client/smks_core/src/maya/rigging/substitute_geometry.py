from maya import cmds


def substitute(output_geometry, new_input_shape):

    cmds.substituteGeometry(output_geometry, new_input_shape)
    return
