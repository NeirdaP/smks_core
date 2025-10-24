"""
usecase:

from maya_tools.src.lib.py_tools.projects.JOBS.facial_fix import restore_controllers
restore_controllers()
"""

import pymel.core as pm

from smks_core.src.smks_utils.logging.utils import get_
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION as NC)
from smks_core.src.maya.nodes.create import create_controller
from smks_core.src.maya.rigging.display import set_auto_color
from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import (
    ShapePreset)


def get_parent_null(core_name: str, side: str):
    """
    Args:
        core_name:
        side:

    Returns:
        Preferably the anim_connected_null, if any, or the classic anim_null.

    """
    name_pattern1 = NC.get_name(core_name=f'{core_name}_anim_connected',
                                side=side, item_type='null')
    name_pattern2 = NC.get_name(core_name=f'{core_name}_anim', side=side,
                                item_type='null')

    parent_null_candidates = pm.ls(name_pattern1, name_pattern2)

    parent_null = None
    length = len(parent_null_candidates)
    if length == 1:
        parent_null = parent_null_candidates[0]
    elif length > 1:
        for null in parent_null_candidates:
            if 'connected' in null.name():
                parent_null = null

    assert parent_null, f'Expected a parent_null, got: {parent_null}'

    return parent_null


def restore_controllers():
    """
    Create an anim controller for each selected joint and connect them to
    each joint's xform attributes (translate, rotate, scale).
    """
    anims = []
    for jnt in pm.ls(sl=True, type='joint'):
        LOGGER.info(f'{get_(1)}- {jnt}')
        side = NC.get_side_from_name(jnt.name())
        core_name = NC.get_core_name(jnt.name())
        matrix = pm.xform(jnt, q=True, ws=True, matrix=True)

        kwargs = {'core_name': core_name, 'side': side, 'matrix': matrix}

        parent_null = get_parent_null(core_name, side)

        LOGGER.info(f'{get_(2)}parent_null: {parent_null}')
        anim = create_controller(parent=parent_null,
                                 scale=(jnt.radius.get() * .5, ) * 3,
                                 line_width=2,
                                 shape_preset=ShapePreset.CUBE, **kwargs)
        anim.t.connect(jnt.t)
        anim.r.connect(jnt.r)
        anim.s.connect(jnt.s)
        anims.append(anim)
    set_auto_color(anims)
