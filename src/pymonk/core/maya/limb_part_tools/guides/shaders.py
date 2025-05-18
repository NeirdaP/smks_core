from maya import cmds

from smks_core.src.colors.data_formats import Color
from smks_core.src.maya.colors.utils import get_rgb_code_from_name
from smks_core.src.maya.naming_conventions.sides import SideName
from smks_core.src.maya.shaders import create_shader, ShaderType

from smks_core.src.pymonk.core.maya.limb_part_tools.guides.enums import (GuideType,
                                                                         GuideColor)


def _check_shader_is_unique(shader_name: str):
    """
    Args:
        shader_name:

    Raises:
        NameError: if more than 1 node is named like shader_name.
    """
    if len(cmds.ls(shader_name)) > 1:
        raise NameError(f'More than 1 node named {shader_name} exist.')


def _create_guide_shader(shader_name: str, color: Color) -> str:

    guide_shader, guide_shading_engine = create_shader(
            shader_type=ShaderType.LAMBERT, shader_name=shader_name,
            use_existing=True)
    guide_shader.incandescence.set(*color)
    guide_shader.transparency.set([1, 1, 1])
    return f'{guide_shader}'


def _init_guide_shader(core_name, color: Color) -> str:
    shader_name = f'{core_name}_guide_lambert'
    if cmds.objExists(shader_name):
        _check_shader_is_unique(shader_name)
        return shader_name
    return _create_guide_shader(shader_name, color)


def _get_base_guide_shader():
    return _init_guide_shader('base', GuideColor.BASE.value)


def _get_tip_guide_shader():
    return _init_guide_shader('tip', GuideColor.TIP.value)


def _get_up_guide_shader():
    return _init_guide_shader('up', GuideColor.UP.value)


def _get_split_guide_shader():
    return _init_guide_shader('split', GuideColor.SPLIT.value)


def get_guide_shader_from_type(guide_type: GuideType) -> str:
    """
    Get a guide shader base on guide_type.
    Args:
        guide_type: guide type name (base, split, up or tip)

    Returns:
        Guide shader.
    """
    _TYPE_TO_SHADER = {GuideType.BASE: _get_base_guide_shader(),
                       GuideType.TIP: _get_tip_guide_shader(),
                       GuideType.UP  : _get_up_guide_shader(),
                       GuideType.SPLIT: _get_split_guide_shader()}
    return _TYPE_TO_SHADER[guide_type]


def get_guide_shader_from_side(guide_side: SideName) -> str:
    """
    Get a guide shader base on guide_type.
    Args:
        guide_side: guide side name

    Returns:
        Guide shader.
    """
    _SIDE_TO_SHADER = {SideName.CENTER: _get_base_guide_shader(),
                       SideName.EXPLICIT_CENTER: _get_base_guide_shader(),
                       SideName.RIGHT: _get_up_guide_shader(),
                       SideName.LEFT  : _get_split_guide_shader()}
    return _SIDE_TO_SHADER[guide_side]