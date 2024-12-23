from maya import cmds


def set_shape_line_width(shape, line_width):
    if line_width > 0:
        cmds.setAttr(f'{shape}.lineWidth', line_width)
