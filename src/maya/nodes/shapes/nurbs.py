from maya import cmds


def set_shape_line_width(shape: str, line_width: float):
    if line_width > 0:
        cmds.setAttr(f'{shape}.lineWidth', line_width)
