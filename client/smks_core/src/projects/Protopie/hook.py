# Standard Libraries
import traceback
import sys

# Maya
from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER

# Core - Pipe
from smks_core.src.pipe.constants import MSH_GRP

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

try:
    from smks_core.src.maya.core.nodes.attributes.constants import (
        ROTATE_ORDERS)
    from smks_core.src.pipe.kabaret.common import (get_scene_info,
                                                   update_vray_attr_from_asset)
    from smks_core.src.pipe.kabaret.organ.bksn import add_to_BKSN

    asset = get_scene_info('asset')
    asset_type = get_scene_info('asset_type')
    LOGGER.info('asset_type: {}'.format(asset_type))
    # Rename existing rig controllers to match wanted naming convention.
    LOGGER.info('renamming rig...')
    rename_dict = {
        'c_position_anim': 'main_ctrl',
        'c_traj_anim': 'walk_ctrl',
    }
    for old, new in rename_dict.items():
        if cmds.objExists(old):
            renamed = cmds.rename(old, new)
            LOGGER.info("{} - renamed '{}' into '{}'".format(
                SPACE, old, renamed))

    # # Offset arms controllers.
    # items = ('FKShoulder_L', 'FKShoulder_R')
    # for item in items:
    #     if cmds.objExists(item):
    #         attr = '.'.join([item, 'r'])
    #         value = (0, 45, 0)
    #         LOGGER.info('Setting {} to {}'.format(attr, value))
    #         cmds.setAttr(attr, *value)

    # Update BKSN
    if asset_type != 'SETS':
        LOGGER.info('Looking for BKSN...')
        bksns = cmds.ls('*_BKSN')
        if not bksns:
            # Create BKSN if missing
            LOGGER.info(
                'No BKSN ({}) could be found in the scene. Creating one')
            bksns.append(add_to_BKSN(MSH_GRP))
        elif len(bksns) > 1:
            raise RuntimeError(
                'More than one BKSN ({}) were found in the scene'.format(
                    bksns))
        else:
            LOGGER.info('{}Updating _BKSN name...'.format(SPACE))
            new_bksn = cmds.rename(bksns[0], '{}_BKSN'.format(asset))
            LOGGER.info('{}Successfully renamed {} into {}'.format(
                SPACE * 2, bksns[0], new_bksn))

    # Update VrayUserAttr
    update_vray_attr_from_asset()

    # Set Rotate Orders
    ro_dict = {
        None: {
            'Main': 'zxy',
        },
        'ctrl': {
            'walk': 'zxy',
            'main': 'zxy',
        },
        'M': {
            'FKHead': 'zyx',
            'FKNeck': 'yzx',
            'FKChest_offset': 'yzx',
            'FKChest': 'yzx',
            'FKSpine1': 'yzx',
            'FKRoot': 'yzx',
            'Root': 'zxy',
            'HipSwinger': 'zyx',
            'IKSpine3': 'zxy',
            'IKhybridSpine3': 'zxy',
            'IKSpine2': 'zxy',
            'IKSpine1': 'zxy',
            'IKhybridSpine1': 'zxy',
            'IKhybridSpine2': 'zxy',
            'IKhybridSpine3': 'zxy',
            'IKSwingSpine1': 'xzy',
        },
        'sided': {
            'FKScapula': 'xzy',
            'FKShoulder': 'xzy',
            'FKElbow': 'xyz',
            'FKWrist': 'zyx',
            'Fingers': 'zxy',
            'IKArm': 'xyz',
            'FKHip': 'xzy',
            'FKHipBend': 'xzy',
            'FKKnee': 'xyz',
            'FKAnkle': 'yzx',
            'FKToes': 'xyz',
            'IKLeg': 'zxy',
            'RollHeel': 'xzy',
            'RollToes': 'xzy',
            'IKToes': 'xzy',
            'RollToesEnd': 'xzy',
        },
    }
    print('{0}TEST HOOK{0}'.format('*' * 80))
    for side, side_items_dict in ro_dict.items():
        for item_base_name, ro in side_items_dict.items():
            items = []
            if side is None:
                items.append(item_base_name)
            elif side == 'sided':
                for sub_side in 'LR':
                    items.append('_'.join([item_base_name, sub_side]))
            else:
                items.append('_'.join([item_base_name, side]))
            missing_items = []
            for item in items:

                attr = '{}.rotateOrder'.format(item)
                if cmds.objExists(attr):
                    new_rotate_order = ROTATE_ORDERS.index(ro)
                    LOGGER.info(
                        "{}changing {}'s rotate order to {} ({})...".format(
                            SPACE, item, ro, new_rotate_order))
                    cmds.setAttr(attr, new_rotate_order)
                else:
                    LOGGER.warning('Unable to find item {}'.format(item))
                    missing_items.append(item)

    # # Patch Eyes
    # for obj in ['LocalEyelidRig_Eye', 'Eye']:
    #     for side in ['_L', '_R']:
    #         item = (obj + side)
    #         if cmds.objExists(item):
    #             cmds.setAttr(item + '.jo', 0, 0, 0, type='float3')
    #             cmds.setAttr(obj + side + '.rotateOrder', 0)


except Exception as e:
    traceback.print_exc()
