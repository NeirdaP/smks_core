import pymel.core as pm

# Core - Utils
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER

from smks_core.src.pymel.core.nodes.constraint_utils import \
    get_weight_alias_list
from smks_core.src.maya.core.decorators import undoable
from smks_core.src.maya.rigging.attributes.reverse import reverse_attributes


def create_config_locs():
    items = pm.ls(sl=True, type='transform')
    for i in range(1, 3):
        config = pm.createNode('transform', n='config_{}_loc_grp'.format(i))
        for item in items:
            LOGGER.info('- {}'.format(item))
            loc = pm.spaceLocator(n='{}_{}_loc'.format(item, i))
            LOGGER.info('{}loc: {}'.format(SPACE, loc))
            pm.parent(loc, config)
            pm.xform(loc, matrix=pm.xform(item, q=True, matrix=True))


@undoable
def apply_config():
    trajs = pm.ls('*:c_traj_anim', type='transform')
    LOGGER.info('trajs:')
    switch_attr = pm.PyNode('c_position_anim.Placement_switch')
    for traj in trajs:
        LOGGER.info('{}- {}'.format(SPACE, traj))
        pos = traj.getParent()
        LOGGER.info('{}pos: {}'.format(SPACE * 2, pos))
        if 'c_position_anim' not in str(pos):
            pos = pos.getParent()
            LOGGER.info('{}pos: {}'.format(SPACE * 2, pos))
        if 'c_position_anim' not in str(pos):
            raise RuntimeError(
                'Unable to find c_position_anim controller from traj')
        LOGGER.info('{}pos: {}'.format(SPACE * 2, pos))
        LOGGER.info('{}Looking for locators from pattern {}'.format(
            SPACE * 2, '{}_?_loc'.format(pos)))
        locs = pm.ls('{}_?_loc'.format(pos), type='transform')
        LOGGER.info('{}locs:'.format(SPACE * 2))
        pos.lineupSize.set(locs[0].scaleX.get())
        # for loc in locs:
        #     LOGGER.info('{}- {}'.format(SPACE * 3, loc))
        #     # pos.translate.set(loc.translate.get())
        #     traj.rotate.set(loc.rotate.get())

        pa_const = pm.parentConstraint(locs, pos, mo=False)
        weights = get_weight_alias_list(pa_const)
        reverse_attributes(weights[1], weights[0])
        pm.connectAttr(switch_attr, weights[1])


@undoable
def connect_visibility():
    trajs = pm.ls('*:c_traj_anim', type='transform')
    LOGGER.info('trajs:')
    switch_attr = pm.PyNode('c_position_anim.Placement_switch')
    for traj in trajs:
        LOGGER.info('{}- {}'.format(SPACE, traj))
        pos = traj.getParent()
        LOGGER.info('{}pos: {}'.format(SPACE * 2, pos))
        if 'c_position_anim' not in str(pos):
            pos = pos.getParent()
            LOGGER.info('{}pos: {}'.format(SPACE * 2, pos))
        if 'c_position_anim' not in str(pos):
            raise RuntimeError(
                'Unable to find c_position_anim controller from traj')
        LOGGER.info('{}pos: {}'.format(SPACE * 2, pos))
        LOGGER.info('{}Looking for locators from pattern {}'.format(
            SPACE * 2, '{}_?_loc'.format(pos)))
        locs = pm.ls('{}_?_loc'.format(pos), type='transform')
        LOGGER.info('{}locs:'.format(SPACE * 2))

        namespace = traj.namespace()
        LOGGER.info('namespace: {}'.format(namespace))

        root = pm.PyNode('{}root'.format(namespace))

        cnd = pm.createNode('condition', n='{}_visibility_cnd'.format(root))
        pm.connectAttr(switch_attr, cnd.firstTerm)
        cnd.secondTerm.set(1)
        pm.connectAttr(locs[0].v, cnd.colorIfFalseR)
        pm.connectAttr(locs[1].v, cnd.colorIfTrueR)
        pm.connectAttr(cnd.outColorR, root.v)

        # pos.lineupSize.set(locs[0].scaleX.get())
        # for loc in locs:
        #     LOGGER.info('{}- {}'.format(SPACE * 3, loc))
        #     # pos.translate.set(loc.translate.get())
        #     traj.rotate.set(loc.rotate.get())

        # pa_const = pm.parentConstraint(locs, pos, mo=False)
        # weights = constraint.get_weight_alias_list(pa_const)
        # attributes.reverse_attributes(weights[1], weights[0])
        # pm.connectAttr(switch_attr, weights[1])


@undoable
def connect_scales():
    positions = pm.ls('*:c_position_anim', type='transform')
    global_position = pm.PyNode('c_position_anim')
    for pos in positions:
        try:
            pm.connectAttr(global_position.sx, pos.globalScale)
        except RuntimeError:
            pm.connectAttr(global_position.sx, pos.size)
