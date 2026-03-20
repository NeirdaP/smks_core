# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER

# Core - Pipe
from smks_core.src.pipe.constants import MSH_GRP

# Core - Maya - Rigging
from smks_core.src.maya.rigging.selection_sets import create_pattern_set


def add_to_BKSN(asset, name_pattern=MSH_GRP):
    """
    Add To BKSN.

    Adds given items to the '#asset#_BKSN' selection set
    Note: This function creates the BKSN set first if it does not
    already exist.
    """
    bksn = create_pattern_set(name_pattern=name_pattern,
                              set_name=get_bksn_name(asset),
                              fill_existing=True)
    LOGGER.debug(f'{bksn=}')
