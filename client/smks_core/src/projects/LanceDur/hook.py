from __future__ import annotations

from smks_core.src.smks_utils.logging import LOGGER
import sys

from smks_core.src.maya.core.animation.utils import remove_all_anim_curves

#  _                                  ____       _   _   _
# | |    ___   __ _  __ _  ___ _ __  / ___|  ___| |_| |_(_)_ __   __ _ ___
# | |   / _ \ / _` |/ _` |/ _ \ '__| \___ \ / _ \ __| __| | '_ \ / _` / __|
# | |__| (_) | (_| | (_| |  __/ |     ___) |  __/ |_| |_| | | | | (_| \__ \
# |_____\___/ \__, |\__, |\___|_|    |____/ \___|\__|\__|_|_| |_|\__, |___/
#             |___/ |___/                                        |___/
logger = LOGGER.getLogger('HOOK')
handler = LOGGER.StreamHandler(sys.stdout)
formatter = LOGGER.Formatter('[HOOK] [%(levelname)s] -> %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)
logger.setLevel(LOGGER.INFO)

#   ____                 ____            _       _
#  / ___|___  _ __ ___  / ___|  ___ _ __(_)_ __ | |_
# | |   / _ \| '__/ _ \ \___ \ / __| '__| | '_ \| __|
# | |__| (_) | | |  __/  ___) | (__| |  | | |_) | |_
#  \____\___/|_|  \___| |____/ \___|_|  |_| .__/ \__|
#                                         |_|
logger.info('Start...')

# Remove Animation Curves
logger.info('Removing all animation curves frm the scene...')
remove_all_anim_curves()

logger.info('End.')
