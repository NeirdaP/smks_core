import logging
import maya.cmds as mc
from smks_core.utils.maya import decorators, shapes
from smks_core.rigging import deformers

SPACE = ' ' * 4


@decorators.undoable
def safe_duplicate(item):
    disabled_envelopes = deformers.disable_deformers(item)
    item_short = item.split('|')[-1].split(':')[-1]
    duplicate_item = mc.duplicate(
        item, rr=True, n='{}_safe_duplicate'.format(item_short))[0]
    ghost_shapes = shapes.get_ghost_shapes(duplicate_item)
    if ghost_shapes:
        logging.info('deleting {} ghost_shapes:'.format(len(ghost_shapes)))
        for ghost_shape in ghost_shapes:
            logging.info('{}- {}'.format(SPACE, ghost_shape))
        mc.delete(ghost_shapes)

    for envelope in disabled_envelopes:
        mc.setAttr(envelope, 1)

    return duplicate_item


@decorators.undoable
def safe_duplicates(items):
    return [safe_duplicate(_) for _ in items]
