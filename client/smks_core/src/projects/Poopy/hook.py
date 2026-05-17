"""Poopy Hook."""
import sys
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER
import traceback

from smks_core.src.maya.core.animation.utils import remove_all_anim_curves
from smks_core.src.maya.core.references_utils import import_references

# import maya.cmds


# GLOBAL VARIABLES ############################################################
#   PRINT VARIABLES
BALISE = '{0} HOOK {0}'.format('#' * 35)

print(BALISE)

# LOGGER SETTING ##############################################################
logger = LOGGER.getLogger()
handler = LOGGER.StreamHandler(sys.stdout)
formatter = LOGGER.Formatter('[HOOK] [%(levelname)s] -> %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)
logger.setLevel(LOGGER.INFO)

# LOG SYS.PATH ################################################################
LOGGER.debug('sys.path:')
for path in sys.path:
    logger.debug('{}- {}'.format(SPACE, path))

try:
    # START ###################################################################
    LOGGER.info('Start...')
    from smks_core.src.pymel.core.nodes.utils import lock_rig

    import_references()
    remove_all_anim_curves()
    lock_rig()

except Exception:
    traceback.print_exc()

finally:
    LOGGER.info('End.\n{}'.format(BALISE))
################################################################################
