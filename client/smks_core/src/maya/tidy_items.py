from maya import cmds

from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER

from smks_core.src.maya.core.nodes.naming.utils import get_namespaces_from_item


def tidy_asset(root_node):
    """Tidy Asset root node according to the pipe."""
    namespace = get_namespaces_from_item(root_node)
    LOGGER.debug('namespace: {}'.format(namespace))

    asset, asset_id = namespace[0].split('_id')
    LOGGER.debug('{}asset: {}'.format(SPACE, asset))
    LOGGER.debug('{}asset_id: {}'.format(SPACE, asset_id))

    relatives = cmds.listRelatives(root_node, p=True, fullPath=True)
    if relatives:
        id_grp = relatives[0]
    else:
        id_grp = ''

    LOGGER.debug('{}id_grp: {}'.format(SPACE, id_grp))
    id_group_short = id_grp.split('|')[-1]
    LOGGER.debug('{}id_group_short: {}'.format(SPACE * 2, id_group_short))

    update_id_grp = False
    if asset_id not in id_group_short:
        LOGGER.debug(
            '{}Wrong id_grp {} detected!'.format(SPACE * 3, id_grp))
        update_id_grp = True
    else:
        LOGGER.debug('{}id_grp {} is OK'.format(
            SPACE * 3, id_grp))

    if id_grp:
        relatives = cmds.listRelatives(id_grp, p=True, fullPath=True)
        if relatives:
            asset_grp = relatives[0]
        else:
            asset_grp = ''
    else:
        asset_grp = ''
    LOGGER.debug('{}asset_grp: {}'.format(SPACE, asset_grp))
    asset_grp_short = asset_grp.split('|')[-1]
    LOGGER.debug('{}asset_grp_short: {}'.format(SPACE * 2, asset_grp_short))

    update_asset_grp = False
    if asset not in asset_grp_short:
        LOGGER.debug('{}Wrong asset_grp {} detected!'.format(
            SPACE * 3, asset_grp))
        update_id_grp = True
        update_asset_grp = True
    else:
        LOGGER.debug('{}asset_grp {} is OK'.format(SPACE * 3, asset_grp))

    if update_asset_grp:
        LOGGER.debug('Updating asset_grp...')
        if not cmds.objExists(asset):
            LOGGER.debug('{}Creating id_grp {}'.format(SPACE, asset_grp))
            asset_grp = cmds.createNode(
                'transform', name=asset, parent='Char')
            LOGGER.debug('{}asset_grp: {}'.format(SPACE, asset_grp))
        else:
            asset_grp = asset

    if update_id_grp:
        LOGGER.debug('Updating id_grp...')
        id_grp = 'id{}'.format(asset_id)
        LOGGER.debug('{}id_grp: {}'.format(SPACE, id_grp))
        id_grp_long = '|'.join([asset_grp, id_grp])
        LOGGER.debug('{}id_grp_long: {}'.format(SPACE, id_grp_long))
        LOGGER.debug('Updating id_grp {}...'.format(id_grp))
        if not cmds.objExists(id_grp_long):
            LOGGER.debug('{}Creating id_grp {}'.format(SPACE, id_grp))
            id_grp_long = cmds.createNode(
                'transform', name=id_grp, parent=asset_grp)
            LOGGER.debug('{}id_grp_long: {}'.format(SPACE, id_grp_long))
        LOGGER.debug('Parenting {} to {}...'.format(root_node, id_grp_long))
        cmds.parent(root_node, id_grp_long)
