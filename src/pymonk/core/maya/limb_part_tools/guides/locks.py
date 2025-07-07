from typing import Optional, List

from maya import cmds
from pymel import core as pm

from smks_core.src.logging.utils import get_
from smks_core.src.logging.singletons import LOGGER

from smks_core.src.maya.create.guide_lock import create_guide_lock
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.nodes.dag.shapes.colors.utils import set_color
from smks_core.src.maya.nodes.attributes.lock import (unlock_item_xforms,
                                                      lock_item_xforms)
from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import \
    ShapePreset
from smks_core.src.maya.nodes.xforms.cmds import (get_world_matrix,
                                                  set_world_matrix)
from smks_core.src.maya.rigging.constants import DEFAULT_TRANSFORM_TYPE
from smks_core.src.maya.pymel_scene import get_selected_transforms

from smks_core.src.pymonk.core.enums.pymonk_enum import PymonkEnum

from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)

from smks_core.src.pymonk.core.maya.limb_part_tools.guides.enums import (
    GuideColor)

from smks_core.src.pymonk.core.maya.limb_part_tools.guides.colors import (
    set_guide_color)
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.checks import (
    is_guide)
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.selection import \
    get_selected_guides
from smks_core.src.pymonk.core.maya.limb_part_tools.related_limb import (
    get_related_limb)


def _get_guide_lock_transform(guide: str) -> Optional[str]:
    """
    Args:
        guide: locked guide node to get lock transform from.

    Returns:
        Name of the transform node that applies a constraint to guide.
    """
    constraints = set(cmds.listConnections(
            guide, s=True, d=False, type='constraint') or [])

    source_connections = set(cmds.listConnections(
            constraints, s=True, d=False, type='transform') or [])
    LOGGER.info(f'source_connections: {source_connections}')
    dest_connections = set(cmds.listConnections(
            constraints, s=False, d=True, type='transform') or [])
    LOGGER.info(f'dest_connections: {dest_connections}')
    transform = source_connections.difference(dest_connections)
    LOGGER.info(f'transform: {transform}')
    if not transform:
        return None
    return list(transform)[0]


@undoable
def lock_guides(guides: List[str], guide_locks_grp: str):
    [_lock_guide(guide, guide_locks_grp) for guide in guides]


@undoable
def unlock_guides(guides: List[str]):
    [_unlock_guide(guide) for guide in guides]


def _unlock_guide(guide: str):
    """

    Args:
        guide:

    Returns:

    """
    LOGGER.info(f'Unlocking guide {guide}...')

    guide_lock = _get_guide_lock_transform(guide)
    if not guide_lock:
        LOGGER.info(f'guide {guide} is not locked.')
        return

    matrix = get_world_matrix(guide)
    cmds.delete(guide_lock)

    limb = get_related_limb(guide)
    set_guide_color(limb, guide)
    unlock_item_xforms(guide)
    set_world_matrix(guide, matrix)


def _lock_guide(guide: str, guide_locks_grp):
    LOGGER.info(f'Locking guide {guide}...')
    # lock_item = create.locator(guide,
    #                            matrix=pm.xform(guide, q=True, ws=True,
    #                                            matrix=True),
    #                            parent=None,
    #                            extra_part='lock',
    #                            transform_type=DEFAULT_TRANSFORM_TYPE)
    radius = cmds.getAttr(f'{guide}.{LimbAttribute.RADIUS}')
    lock_item = create_guide_lock(guide, matrix=get_world_matrix(guide),
                                  parent=guide_locks_grp,
                                  # extra_part='lock',
                                  scale=(radius * 1.4,) * 3,
                                  shape_preset=ShapePreset.AXES,
                                  line_width=PymonkEnum.CONTROLLER_WIDTH,
                                  transform_type=DEFAULT_TRANSFORM_TYPE)
    lock_item_name = f'{lock_item}'
    cmds.parentConstraint(lock_item_name, guide)

    set_color(lock_item_name, GuideColor.LOCK_LOC.value)
    set_color(guide, GuideColor.LOCKED.value)
    lock_item_xforms(guide)


def get_guides_from_locks(guide_locks):
    guides = []
    LOGGER.info(f'Returning guides from {len(guide_locks)} guide_locks...')
    for guide_lock in guide_locks:
        guides.append(is_guide_lock(guide_lock))
    return guides


def is_guide_lock(item):
    LOGGER.info(f'{get_(0)}Checking if item: {item} is a guide_lock...')
    LOGGER.info(f'{get_(1)}Listing constrains...')
    for constraint in pm.listConnections(f'{item}', p=False,
                                         type='constraint'):
        LOGGER.info(f'{get_(2)}- {constraint}')
        for connection in pm.listConnections(constraint, p=False,
                                             type='transform'):
            if is_guide(connection):
                LOGGER.info(f'{get_(3)}connection: {connection} is a '
                            f'guide!')
                return connection
    return False


def get_selected_guide_locks():
    return [_ for _ in get_selected_transforms() if is_guide_lock(_)]


def unlock_selected_guides():
    selected_guides = get_selected_guides()
    selected_guide_locks = get_selected_guide_locks()
    selected_guides.extend(get_guides_from_locks(selected_guide_locks))
    selected_guides = [f'{_}' for _ in set(selected_guides)]
    unlock_guides(selected_guides)
