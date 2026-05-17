"""Hook Module."""
import sys
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER
import traceback
import maya.cmds

from smks_core.src.maya.core.animation.utils import remove_anim_curves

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
logger.debug('sys.path:')
for path in sys.path:
    logger.debug('{}- {}'.format(SPACE, path))

try:
    # START ###################################################################
    logger.info('Start...')
    from smks_core.src.maya.core.references_utils import import_references
    from smks_core.src.pymel.core.nodes.utils import lock_rig
    from smks_core.src.projects import (
        SupaClashSelectionSetsBuilder)

    sets_builder = SupaClashSelectionSetsBuilder()
    all_anim_set = sets_builder.create_character_sets()

    # Animation Curves
    LOGGER.info('all_anim_set: {}'.format(all_anim_set))
    remove_anim_curves(anim_set_name=all_anim_set)
    # -----------------------------------------------------------------------

    # Import from Ref ---------------------------------------------------------
    logger.info('Importing references...')
    import_references()

    SCALE_TABLE = {
        'Barbarian': 10.0,
        'King': 10.0,
        'Goblin': 7.0,
        'SpearGoblin': 7.0,
        # 'KingTower': 10.0,
        # 'PrincessTower': 10.0,
        'Barrier': 5.0,
        'Cannon': 1.0,
        'Spear': 10.0,
        'Target': 1.0,
        # 'Tree': 10.0,
        'Camp': 10.0,
    }
    asset = get_scene_info('asset')
    logger.info('asset: {}'.format(asset))

    asset_type = get_scene_info('asset_type')
    logger.info('asset_type: {}'.format(asset_type))

    logger.info('Getting scale_value from SCALE_TABLE...')
    scale_value = SCALE_TABLE.get(asset, 1.0)
    logger.info('scale_value: {}'.format(scale_value))

    maya.cmds.lockNode('*', lock=False)
    if asset_type == 'CHARS':
        maya.cmds.setAttr('placer_Ctrl.Character_Scale', scale_value)
        # root_item = 'cRoot'
        # logger.info('Unlocking root_item: {}'.format(root_item))
        # if maya.cmds.objExists(root_item):
        #     scene.lock_node(root_item, False)
        # rig_tools.clean_rig()
    elif asset_type == 'PROPS':
        maya.cmds.setAttr(
            'c_position_anim.scale', scale_value, scale_value, scale_value)
    else:
        LOGGER.warning('Unrecognized asset_type {}'.format(asset_type))

    sides = ('Lf', 'Rt')
    items = (
        'armFk',
        'legFk',
    )
    for side in sides:
        for item in items:
            for increment in (1, 2):
                item_name = '{}_{}_{}_Ctrl'.format(side, item, increment)
                for channel in ('scale', 'sx', 'sy', 'sz'):
                    maya.cmds.setAttr(
                        '{}.{}'.format(item_name, channel),
                        keyable=True, lock=False)

    lock_rig()

except Exception:
    traceback.print_exc()

finally:
    logger.info('End.\n{}'.format(BALISE))
###############################################################################
