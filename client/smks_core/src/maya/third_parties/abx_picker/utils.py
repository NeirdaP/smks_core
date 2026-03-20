# Maya
from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER

# Core - Pipe
from smks_core.src.pipe.constants import FACIAL_NS

# Core - Maya
from smks_core.src.maya.naming_conventions.supamonks.constants import (
    ANIMATION_CONTROLLERS_SET)

# Local Imports
from .constants import ABX_NODE_TYPE, ABX_SUFFIX
from .decorators import display_selection_afterwards


# region Public Functions
def get_scene_pickers() -> list[str]:
    """
    Returns:
        list of abx_picker nodes in the scene.
    """
    return [node for node in cmds.ls(type=ABX_NODE_TYPE)
            if node.endswith(ABX_SUFFIX)]


def select_l_brow(picker_prefix, side='l', *args, **kwargs):
    _select_brow(picker_prefix, side=side, *args, **kwargs)


def select_r_brow(picker_prefix, side='r', *args, **kwargs):
    _select_brow(picker_prefix, side=side, *args, **kwargs)


def select_l_eye(picker_prefix, side='l', *args, **kwargs):
    _select_eye(picker_prefix, side=side, *args, **kwargs)


def select_r_eye(picker_prefix, side='r', *args, **kwargs):
    _select_eye(picker_prefix, side=side, *args, **kwargs)


def select_brows_all(picker_prefix, side='*', *args, **kwargs):
    _select_brow(picker_prefix, side=side, *args, **kwargs)


def select_eyes_all(picker_prefix, side='*', *args, **kwargs):
    _select_eye(picker_prefix, side=side, *args, **kwargs)


def select_nose_all(picker_prefix, side='*', *args, **kwargs):
    _select_patterns(picker_prefix=picker_prefix, side=side,
                     patterns=('nose', 'nostril'), extra_prefix=FACIAL_NS,
                     *args, **kwargs)


def select_mouth_all(picker_prefix, side='*', *args, **kwargs):
    _select_patterns(
        picker_prefix=picker_prefix,
        side=side,
        patterns=('mouth', 'lip', 'teeth', 'tongue', 'corner', 'jaw'),
        extra_prefix=FACIAL_NS,
        *args, **kwargs)
    # Add teeth which is outside of facial namespace
    kwargs['add'] = True
    _select_patterns(
        picker_prefix=picker_prefix,
        side=side,
        patterns=('teeth', ),
        extra_prefix=None,
        *args, **kwargs)


def select_body(picker_prefix, side='*', *args, **kwargs):
    """Select Body"""
    _select_patterns(
        picker_prefix=picker_prefix,
        side=side,
        patterns=('*', ),
        extra_prefix=None,
        *args, **kwargs)
    kwargs['deselect'] = True
    select_facial(picker_prefix, side=side, *args, **kwargs)


def select_facial(picker_prefix, side='*', *args, **kwargs):
    """Select Facial"""
    _select_patterns(
        picker_prefix=picker_prefix,
        side=side,
        patterns=('*', ),
        extra_prefix=FACIAL_NS,
        *args, **kwargs)
    kwargs['add'] = True
    select_brows_all(picker_prefix, *args, **kwargs)
    select_eyes_all(picker_prefix, *args, **kwargs)
    select_nose_all(picker_prefix, *args, **kwargs)
    select_mouth_all(picker_prefix, *args, **kwargs)


def select_all(picker_prefix, side='*', *args, **kwargs):
    """Select Body and Facial"""
    select_body(picker_prefix, side=side, *args, **kwargs)
    kwargs['add'] = True
    select_facial(picker_prefix, side=side, *args, **kwargs)


@display_selection_afterwards
def select_remains(picker_prefix, side='*', *args, **kwargs):
    """Select Body and Facial"""
    select_all(picker_prefix, side=side, *args, **kwargs)
    cmds.select(ANIMATION_CONTROLLERS_SET, d=True)


@display_selection_afterwards
def select_additional(picker_prefix,
                      additional_set='additional_anim_set', *args, **kwargs):
    cmds.select(f'{picker_prefix}{additional_set}', *args, **kwargs)
# endregion


# region private functions
def _compute_namespace(picker_prefix: str, extra_prefix: str) -> str:
    """TODO: Use Naming Convention instead"""
    return ''.join([_f for _f in [picker_prefix, extra_prefix] if _f])


def _compute_name(namespace: str, side: str, extra_part: str,
                  suffix: str) -> str:
    """TODO: Use Naming Convention instead"""
    return f'{namespace}{side}{extra_part}*{suffix}'


@display_selection_afterwards
def _select_patterns(picker_prefix, patterns, side='*', suffix='anim',
                     extra_prefix=None, *args, **kwargs):

    LOGGER.info(f'{patterns=}')
    if side != '*':
        side = f'{side}_'
    if suffix:
        suffix = f'_{suffix}'
    namespace = _compute_namespace(picker_prefix, extra_prefix)
    name_patterns = [_compute_name(namespace, side, _, suffix) for _ in
                     patterns]
    LOGGER.info(f'{name_patterns=}')
    controllers = cmds.ls(name_patterns, r=True, type='transform')
    LOGGER.info(f'{controllers=}')
    cmds.select(controllers, *args, **kwargs)

def _select_brow(picker_prefix, side, *args, **kwargs):
    _select_patterns(picker_prefix=picker_prefix, side=side,
                     patterns=('brow', ), extra_prefix=FACIAL_NS,
                     *args, **kwargs)

def _select_eye(picker_prefix, side, *args, **kwargs):
    _select_patterns(picker_prefix=picker_prefix, side=side,
                     patterns=('eye', 'lid'), extra_prefix=FACIAL_NS,
                     *args, **kwargs)
# endregion