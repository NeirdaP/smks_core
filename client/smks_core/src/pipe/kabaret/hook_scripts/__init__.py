import sys
import logging

from maya import cmds


def get_hook_logger():
    # LOGGER SETTING ##########################################################
    logger = logging.getLogger()
    handler = logging.StreamHandler(sys.stdout)
    formatter = logging.Formatter('[HOOK] [%(levelname)s] -> %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    return logger, handler


def log_balise(text, logger, balise='#' * 35):
    logger.info('{0} {1} {0}'.format(balise, text))


def log_start(logger):
    log_balise('Start', logger)


def log_end(logger):
    log_balise('End', logger)


def hook_remove_all_anim_curves(logger):
    from smks_core.src.maya.core.animation.utils import remove_all_anim_curves
    logger.info('Removing All Anim Curves...')
    remove_all_anim_curves()


def get_asset_name(flow_object, logger):
    logger.info('flow_object: {}'.format(flow_object))
    logger.info('flow_object._asset: {}'.format(flow_object._asset))
    logger.info('flow_object._asset.name(): {}'.format(
        flow_object._asset.name()))
    asset_name = flow_object._asset.name()
    logger.info('aset_name: {}'.format(asset_name))
    return asset_name


def remove_eyes_msh(logger, pattern='msh_?_eye_grp', indent=0):
    from smks_core.src.smks_utils.logging.indent import Indent
    ind = Indent(indent)
    logger.info('{}Checking eye msh_grps from pattern \'{}\' ...'.format(
        ind.nt(), pattern))
    msh_grps = cmds.ls(pattern, long=True)
    logger.info('{}msh_grps: {}'.format(ind.nt(1), msh_grps))
    if msh_grps:
        logger.info('{}Eyes msh_grps duplicates to remove detected.'.format(
            ind.nt(2)))
        for msh_grp in msh_grps:
            logger.info('{}- {}'.format(ind.nt(3), msh_grp))
            logger.warning('{}Deleting unwanted duplicate: {}'.format(
                ind.nt(4), msh_grp))
            result = cmds.delete(msh_grp)
            logger.info('{}result: {}'.format(ind.nt(5), result))
            if cmds.ls(msh_grp):
                logger.error('{}msh_grp could not be deleted.'.format(
                    ind.nt(6)))
            else:
                logger.info('{}Sucessfully deleted.'.format(ind.nt(5)))


def remove_unkown_plugins(logger):
    # Remove Plugins
    for node in cmds.ls(type="unknown"):
        print(("Removing unknown node {}".format(node)))
        cmds.lockNode(node, l=False)
        cmds.delete(node)
    for p in (cmds.unknownPlugin(q=True, l=True) or []):
        print(("Cleaning unknown plugin {}".format(p)))
        for node_type in cmds.unknownPlugin(p, q=True, nodeTypes=True):
            cmds.delete(cmds.ls(type=node_type))
        for data_type in cmds.unknownPlugin(p, q=True, dataTypes=True):
            cmds.delete(cmds.ls(type=data_type))
        cmds.unknownPlugin(p, remove=True)


def update_automonk_pickers():
    from smks_core.src.maya.rigging.automonk import pickers
    pickers.update_pickers()


def reset_attributes(logger):
    from smks_core.src.smks_utils.logging.constants import SPACE
    from smks_core.src.pymel.core.nodes.attributes.utils import \
        store_reset_data_for_all_attributes
    for side in 'lr':
        for limb, value in (['arm', 0], ['leg', 1]):
            switch_controller = '{}_{}_switch_anim'.format(side, limb)
            logger.info('Setting value {} on {}'.format(
                value, switch_controller))
            cmds.setAttr('{}.ik'.format(switch_controller), value)
            logger.info('{}Storing {} default values'.format(
                SPACE, switch_controller))
            store_reset_data_for_all_attributes(switch_controller)


def lock_eyelids(logger,
                 patterns=('facial:*lidLow_skin_anim',
                           'facial:*lidHigh_skin_anim')):
    from smks_core.src.smks_utils.logging.constants import SPACE
    logger.info('Locking eyelid controllers...')
    lid_anims = cmds.ls(patterns)
    if len(lid_anims) != 4:
        raise IndexError(f'Expected 4 lid controllers, found {len(lid_anims)}')
    for lid_anim in lid_anims:
        logger.info(f'{SPACE}- \'{lid_anim}\'')
        for channel in ('ts'):
            for axis in ('xyz'):
                attr = '{}.{}{}'.format(lid_anim, channel, axis)
                logger.info(f'{SPACE * 2}- Locking \'{attr}\'')
                cmds.setAttr(attr, lock=True)


def patch_eyes(default_value=0.01):
    from smks_core.src.pymel.automonk.utils import eyeball_fade_limit
    for side in 'lr':
        eyeball_fade_limit(side, default_value)
