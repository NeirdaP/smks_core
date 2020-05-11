"""Rigging Name Module."""
import maya.cmds
from smks_core.utils.maya import name
from . import lib


def get_item_side(item):
    """Return item side."""
    if '_' not in item:
        logging.error("Given item ('{}') has no '_' in its name.".format(item))
        return None
    item_short_name = name.get_item_short_name(item)
    splits = item_short_name.split('_')
    return splits[lib.SIDE_INDEX]
