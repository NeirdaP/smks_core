import pymel.core as pm
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.pymel.core.nodes.attributes.utils import (rig_aim_micro)


def run(items, center_item, base_name):
    LOGGER.info('Rigging {} items...'.format(len(items)))
    up_item = pm.spaceLocator(n='{}_up_loc'.format(base_name))
    up_pos = pm.xform(center_item, q=True, ws=True, t=True)
    up_offset = (0, 1, 0)
    up_pos = [a + b for a, b in zip(up_pos, up_offset)]
    pm.xform(up_item, ws=True, t=up_pos)

    for item in items:
        rig_aim_micro(item, center_item, up_item, base_name)
    LOGGER.info('Done.')
