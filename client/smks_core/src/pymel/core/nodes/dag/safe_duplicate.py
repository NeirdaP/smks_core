# Maya
from maya import cmds

# Pymel
import pymel.core as pm
from pymel.core.nodetypes import Transform, Joint

# Core - Utils
from smks_core.src.smks_utils.python import check_type
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.nodes.attributes.constants import XFORM_ATTS_EXTENDED
from smks_core.src.maya.nodes.deformers.tools import (disable_deformers as
                                                      _disable_deformers)

# Core - Pymel
from smks_core.src.pymel.core.virtual_instances.utils import get_pymel_item

# Local Relative Imports
from .shapes.utils import get_ghost_shapes


@undoable
def safe_duplicate(item: Transform | Joint,
                   suffix: str=None,
                   disable_deformers=True,
                   unlock=True) -> Transform:
    """
    Args:
        item:
        suffix:
        disable_deformers:
        unlock:

    Returns:
        Pymel Transform
    """
    if item is None:
        raise RuntimeError(f'Expected a maya item to safe_duplicate, got '
                           f'{item}.')

    if suffix is None:
        suffix = 'safe_duplicate'
    check_type(item, (Transform, Joint), 'item')

    item = get_pymel_item(item)

    disabled_envelopes = None
    if disable_deformers:
        disabled_envelopes = _disable_deformers(item)

    # Get item node name to avoid weird names including parents on duplicate
    duplicate_name = f'{item.nodeName(stripNamespace=True)}_{suffix}'

    duplicate_item = pm.duplicate(item, rr=True, n=duplicate_name)[0]
    ghost_shapes = get_ghost_shapes(f'{duplicate_item}')
    if ghost_shapes:
        pm.delete(ghost_shapes)

    for envelope, value in disabled_envelopes.items():
        cmds.setAttr(envelope, value)

    if unlock:
        for attr in XFORM_ATTS_EXTENDED:
            pm.setAttr(f'{duplicate_item}.{attr}', lock=False)

    return duplicate_item


# @decorators.undoable
def safe_duplicates(items):
    duplicates = []
    for item in items:
        LOGGER.debug(f'item: {item}')
        duplicate = safe_duplicate(item)
        LOGGER.debug(f'duplicate: {duplicate}')
        duplicates.append(duplicate)
    LOGGER.debug(f'duplicates: {duplicates}')
    return duplicates
