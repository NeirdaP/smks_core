from maya import cmds

from smks_core.src.maya.rigging.script_curve import get_curve_script


def set_shape_line_width(shape: str, line_width: float):
    if line_width > 0:
        cmds.setAttr(f'{shape}.lineWidth', line_width)


def get_curve_scripts(items):
    """Get Curve Scripts from Items."""
    curve_scripts = {}
    for item in items:
        curve_script = get_curve_script(item, return_transform_name=True)
        curve_scripts.update(curve_script)
    return curve_scripts
