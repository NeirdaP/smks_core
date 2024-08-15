from maya import cmds


def get_shape_color(shape) -> int:
    return cmds.getAttr(f'{shape}.overrideColor')
