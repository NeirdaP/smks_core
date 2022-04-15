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


def remove_all_anim_curves(logger):
    from smks_core.utils.maya import animation
    logger.info('Removing All Anim Curves...')
    animation.remove_all_anim_curves()


def get_asset_name(flow_object, logger):
    logger.info('flow_object: {}'.format(flow_object))
    logger.info('flow_object._asset: {}'.format(flow_object._asset))
    logger.info('flow_object._asset.name(): {}'.format(
        flow_object._asset.name()))
    asset_name = flow_object._asset.name()
    logger.info('aset_name: {}'.format(asset_name))
    return asset_name


def remove_eyes_msh(logger):
    from smks_core.logging import SPACE
    logger.info('{}Need to remove duplicate_eyes on this asset...'.format(
        SPACE))
    msh_grps = cmds.ls('msh_?_eye_grp', long=True)
    logger.info('{}msh_grps: {}'.format(SPACE * 2, msh_grps))
    for msh_grp in msh_grps:
        logger.info('{}- {}'.format(SPACE * 3, msh_grp))
        logger.warning('{}Deleting unwanted duplicate: {}'.format(
            SPACE * 4, msh_grp))
        result = cmds.delete(msh_grp)
        logger.info('{}result: {}'.format(SPACE * 5, result))
        if cmds.ls(msh_grp):
            logger.error('{}msh_grp could not be deleted.'.format(
                SPACE * 6))
        else:
            logger.info('{}Sucessfully deleted.'.format(SPACE * 5))


def remove_unkown_plugins(logger):
    # Remove Plugins
    for p in cmds.unknownPlugin(q=True, l=True):
        logger.info("Cleaning unknown plugin {}".format(p))
        cmds.unknownPlugin(p, remove=True)


def update_automonk_pickers():
    from smks_core.rigging.automonk import pickers
    pickers.update_pickers()


def reset_attributes(logger):
    from smks_core.rigging import reset_attributes
    from smks_core.logging import SPACE
    for side in 'lr':
        for limb, value in (['arm', 0], ['leg', 1]):
            switch_controller = '{}_{}_switch_anim'.format(side, limb)
            logger.info('Setting value {} on {}'.format(
                value, switch_controller))
            cmds.setAttr('{}.ik'.format(switch_controller), value)
            logger.info('{}Storing {} default values'.format(
                SPACE, switch_controller))
            reset_attributes.store_reset_attr_data(switch_controller)
