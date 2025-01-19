from maya import cmds

from smks_core.maya.display import get_rgb_code_from_name
from smks_core.maya.naming_conventions.sides import SideName
from smks_core.maya.shaders import create_shader

from smks_core.pymonk.enums.guides_enum import GuideType
from smks_core.pymonk.maya.builders.enums import GuideSides, GuideColors


def _check_shader_is_unique(shader_name: str):
    """
    Args:
        shader_name:

    Raises:
        NameError: if more than 1 node is named like shader_name.
    """
    if len(cmds.ls(shader_name)) > 1:
        raise NameError(f'More than 1 node named {shader_name} exist.')


def _create_guide_shader(shader_name: str, color) -> str:

    guide_shader, guide_shading_engine = create_shader(shader_type='lambert',
                                                       shader_name=shader_name,
                                                       use_existing=True)
    guide_shader.incandescence.set(get_rgb_code_from_name(color))
    guide_shader.transparency.set([1, 1, 1])
    return f'{guide_shader}'


def _init_guide_shader(core_name, color) -> str:
    shader_name = f'{core_name}_guide_lambert'
    if cmds.objExists(shader_name):
        _check_shader_is_unique(shader_name)
        return shader_name
    return _create_guide_shader(shader_name, color)


BASE_GUIDE_SHADER = _init_guide_shader('base', GuideColors.BASE)
TIP_GUIDE_SHADER = _init_guide_shader('tip', GuideColors.TIP)
UP_GUIDE_SHADER = _init_guide_shader('up', GuideColors.UP)
SPLIT_GUIDE_SHADER = _init_guide_shader('split', GuideColors.SPLIT)


_TYPE_TO_SHADER = {GuideType.BASE   : BASE_GUIDE_SHADER,
                   GuideType.TIP    : TIP_GUIDE_SHADER,
                   GuideType.UP     : UP_GUIDE_SHADER,
                   GuideType.SPLIT  : SPLIT_GUIDE_SHADER}
_SIDE_TO_SHADER = {GuideSides.CENTER: BASE_GUIDE_SHADER,
                   GuideSides.RIGHT : UP_GUIDE_SHADER,
                   GuideSides.LEFT  : SPLIT_GUIDE_SHADER}


def get_guide_shader_from_type(guide_type: str) -> str:
    """
    Get a guide shader base on guide_type.
    Args:
        guide_type: guide type name (base, split, up or tip)

    Returns:
        Guide shader.
    """
    return _TYPE_TO_SHADER[guide_type]

def get_guide_shader_from_side(guide_side: SideName) -> str:
    """
    Get a guide shader base on guide_type.
    Args:
        guide_side: guide side name

    Returns:
        Guide shader.
    """
    return _SIDE_TO_SHADER.get(guide_side)