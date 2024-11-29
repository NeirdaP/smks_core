from smks_core.logging import LOGGER, SPACE
import pymel.core as pm
from smks_core.maya.decorators import undoable
from smks_core.maya.nodes.attributes.constants import XFORM_ATTS_EXTENDED
from smks_core.maya.nodes.deformers.tools import (disable_deformers as
                                                  _disable_deformers)
from smks_core.maya.pymel.virtual_instances.get import get_pymel_item
from smks_core.maya.nodes.shapes.get.pymel import get_ghost_shapes

@undoable
def safe_duplicate(item, suffix='safe_duplicate', disable_deformers=True,
                   unlock=True):
    """
    :rtype: pm.Transform
    """
    if item is None:
        raise RuntimeError(f'Expected a maya item to safe_duplicate, got '
                           f'{item}.')
    if isinstance(item, (list, tuple, dict)):
        raise RuntimeError('Please provide only one input item to duplicate')
    item = get_pymel_item(item)

    disabled_envelopes = []
    if disable_deformers:
        disabled_envelopes = _disable_deformers(item)

    # Get item node name to avoid weird names including parents on duplicate
    duplicate_name = f'{item.nodeName(stripNamespace=True)}_{suffix}'
    LOGGER.debug(f'duplicate_name: {duplicate_name}')

    duplicate_item = pm.duplicate(item, rr=True, n=duplicate_name)[0]
    ghost_shapes = get_ghost_shapes(duplicate_item)
    if ghost_shapes:
        LOGGER.debug(f'deleting {len(ghost_shapes)} ghost_shapes:')
        for ghost_shape in ghost_shapes:
            LOGGER.debug(f'{SPACE}- {ghost_shape}')
        pm.delete(ghost_shapes)

    for envelope in disabled_envelopes:
        pm.setAttr(envelope, 1)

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
