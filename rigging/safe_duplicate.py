from smks_core.utils.python import logging_tools
import pymel.core as pm
from smks_core.utils.maya import decorators
from smks_core.utils.maya import pymel_tools
from smks_core.utils.maya import shapes
from smks_core.rigging import deformers

SPACE = ' ' * 4
LOGGER = logging_tools.get_smks_core_logger()


@decorators.undoable
def safe_duplicate(item, suffix='safe_duplicate', disable_deformers=True):
    """
    :rtype: pm.Transform
    """
    if item is None:
        raise RuntimeError(
            'Expected a maya item to safe_duplicate, got {}'.format(item))
    if isinstance(item, (list, tuple, dict)):
        raise RuntimeError('Please provide only one input item to duplicate')
    item = pymel_tools.get_pymel_item(item)

    disabled_envelopes = []
    if disable_deformers:
        disabled_envelopes = deformers.disable_deformers(item)

    # Get item node name to avoid weird names including parents on duplicate
    duplicate_name = '{}_{}'.format(item.nodeName(stripNamespace=True), suffix)
    LOGGER.info('duplicate_name: {}'.format(duplicate_name))

    duplicate_item = pm.duplicate(item, rr=True, n=duplicate_name)[0]
    ghost_shapes = shapes.get_ghost_shapes(duplicate_item)
    if ghost_shapes:
        LOGGER.info('deleting {} ghost_shapes:'.format(len(ghost_shapes)))
        for ghost_shape in ghost_shapes:
            LOGGER.info('{}- {}'.format(SPACE, ghost_shape))
        pm.delete(ghost_shapes)

    for envelope in disabled_envelopes:
        pm.setAttr(envelope, 1)

    return duplicate_item


# @decorators.undoable
def safe_duplicates(items):
    duplicates = []
    for item in items:
        LOGGER.info('item: {}'.format(item))
        duplicate = safe_duplicate(item)
        LOGGER.info('duplicate: {}'.format(duplicate))
        duplicates.append(duplicate)
    LOGGER.info('duplicates: {}'.format(duplicates))
    return duplicates
