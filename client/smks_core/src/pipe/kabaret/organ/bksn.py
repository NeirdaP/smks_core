from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.rigging.selection_sets import create_pattern_set


def add_to_BKSN(asset, name_pattern='msh_grp'):
    """
    Add To BKSN.

    Adds given items to the '#asset#_BKSN' selection set
    Note: This function creates the BKSN set first if it does not
    already exist.
    """
    bksn = create_pattern_set(name_pattern=name_pattern,
                              set_name=get_bksn_name(asset),
                              fill_existing=True)
    LOGGER.debug('bksn: {}'.format(bksn))
