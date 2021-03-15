import logging
import pymel.core as pm
from smks_core.utils.maya import decorators, shapes
from smks_core.rigging import deformers

SPACE = ' ' * 4


@decorators.undoable
def safe_duplicate(item, suffix='safe_duplicate'):
    disabled_envelopes = deformers.disable_deformers(item)
    item_short = item.split('|')[-1].split(':')[-1]
    duplicate_item = pm.duplicate(
        item, rr=True, n='{}_{}'.format(item_short, suffix))[0]
    ghost_shapes = shapes.get_ghost_shapes(duplicate_item)
    if ghost_shapes:
        logging.info('deleting {} ghost_shapes:'.format(len(ghost_shapes)))
        for ghost_shape in ghost_shapes:
            logging.info('{}- {}'.format(SPACE, ghost_shape))
        pm.delete(ghost_shapes)

    for envelope in disabled_envelopes:
        pm.setAttr(envelope, 1)

    return duplicate_item


# @decorators.undoable
def safe_duplicates(items):
    duplicates = []
    for item in items:
        logging.info('item: {}'.format(item))
        duplicate = safe_duplicate(item)
        logging.info('duplicate: {}'.format(duplicate))
        duplicates.append(duplicate)
    logging.info('duplicates: {}'.format(duplicates))
    return duplicates
