"""Tools Module."""
import os
import getpass
from smks_core.utils.python import logging_tools
import maya.cmds as mc
from smks_core.utils.maya import scene
from smks_core.utils.maya import naming
from smks_core.rigging import selection_sets
from smks_core.pipe import kabaret_tools as kbt


SPACE = ' ' * 4
LOGGER = logging_tools.get_smks_core_logger()


def get_current_user():
    """
    Return the current user using getpass.getuser().
    :return: current user
    :rtype: str
    """
    current_user = getpass.getuser()
    if current_user:
        LOGGER.debug("current_user: '{}'".format(current_user))
    else:
        raise RuntimeError(
            "Can't get any current user name from getpass.getuser().")
    return current_user


def get_project_user_path(project, user=None):
    if user is None:
        user = get_current_user()
    return os.path.join(
        kbt.get_project_users_path(project), user)


def asset_smart_split(item=None):
    """Asset Smart Split.

    Reads an item name to guess the namespace pattern
    Return asset_name, asset_id and core_name
    # examples:
    # - 'name_id' (TFOU)
    # - 'name:id' (?)
    # - 'chars:name:id:for_anim' (MINUS)
    # - CHR_ENM_name_rig_id (RKB)
    # - CHR_HER_name_rig_id (RKB)
    # - CHR_HER_ANG_name_rig_id (RKB)
    """
    if not item:
        raise NameError("No item given")

    LOGGER.debug('Start()...')

    name_parts = item.split(':')
    name_parts_amount = len(name_parts)

    name_info = {
        'core_name': name_parts[-1],
        'asset_name': None,
        'asset_id': None
    }

    LOGGER.debug('Looking for namespace_pattern...')
    # Pattern 1 ( RKB ) or 2 ( TFOU ) ...
    if name_parts_amount > 1 and name_parts_amount < 4:

        # Define namespace
        if name_parts_amount == 2:
            namespace, core_name = name_parts
        elif name_parts_amount == 3:
            namespace, facial, core_name = name_parts
        LOGGER.debug('namespace: {}'.format(namespace))

        # Split namespace
        namespace_parts = namespace.split('_')
        namespace_parts_amount = len(namespace_parts)

        # Pattern 1 ( RKB ) a or b...
        if namespace_parts[0] == 'CHR' and \
                namespace_parts[1] in ('HER', 'ENM'):
            LOGGER.debug('Pattern 1 ( RKB )')

            # Pattern 1.a  [ CHR_ENM_name_rig_id ]
            if namespace_parts_amount == 5 and namespace_parts[3] == 'rig':
                LOGGER.debug('Pattern 1.a')

                name_info['asset_name'] = namespace_parts[2]
                name_info['asset_id'] = namespace_parts[4]

            # Pattern 1.b  [ CHR_HER_ANG_name_rig_id ]
            elif \
                    namespace_parts_amount == 6 and\
                    namespace_parts[2] == 'ANG' and\
                    namespace_parts[4] == 'rig':
                LOGGER.debug('Pattern 1.b')

                name_info['asset_name'] = namespace_parts[4]
                name_info['asset_id'] = namespace_parts[5]

        # Pattern 2 (TFOU)  [ name_id ]
        elif name_parts_amount > 1 and name_parts_amount < 4 and\
                '_id' in name_parts[0]:
            LOGGER.debug("Pattern 2: ('Asset Name'_id#)")

            if 'id' in namespace_parts[-1]:
                name_info['asset_name'] = '_'.join(namespace_parts[:-1])
                name_info['asset_id'] = namespace_parts[-1].replace('id', '')

    # Pattern 3  ( MINUS )  [ chars:name:id:for_anim ]
    elif \
            name_parts_amount == 5 and\
            name_parts[0] in ('CHARS', 'CAMS') and\
            'id' in name_parts[2] and\
            name_parts[3] == 'ForAnim':
        LOGGER.debug('Pattern 3  ( MINUS )')

        name_info['asset_name'] = name_parts[1]
        name_info['asset_id'] = name_parts[2]

    # Default
    else:
        LOGGER.debug('Failed to identify namespace_pattern.')
        raise RuntimeError(
            'Unable to identify any namespace_pattern from selection')

    if not name_info:
        raise RuntimeError('name_info corrupted: {}'.format(name_info))

    LOGGER.debug('name_info: {}'.format(name_info))
    return name_info


def get_selected_assets(get_ids=False):
    """
    Get Selected Assets.

    Returns the asset_name of selected objects
    (if asset_smart_split can identify it).
    """
    selected_items = scene.get_selection(long_name=False)

    asset_names = []
    asset_ids = []

    for item in selected_items:
        name_parts = asset_smart_split(item=item)
        LOGGER.debug('name_parts: {}'.format(name_parts))

        asset_name = name_parts.get('asset_name', None)
        asset_id = name_parts.get('asset_id', None)
        core_name = name_parts.get('core_name', None)

        if not asset_name or not asset_id or not core_name:
            LOGGER.debug('asset_name: {}'.format(asset_name))
            LOGGER.debug('asset_id: {}'.format(asset_id))
            LOGGER.debug('core_name: {}'.format(core_name))
            LOGGER.debug("Unable to get asset name from {}.".format(item))
        else:
            if asset_name not in asset_names:
                asset_names.append(asset_name)
                asset_ids.append(asset_id)

    if get_ids:
        return asset_ids
    else:
        return asset_names


def update_bksn_members_vray_attr_from_asset(asset):
    # asset_name = path_tools.get_scene_info('asset').split('=')[-1]
    asset_name = kbt.get_asset_name(asset)
    core_name = '{}_BKSN'.format(asset_name)
    bksn_sets = mc.ls(
        core_name, '{}_STATIC'.format(core_name), type='objectSet')
    bksn_members = []
    for bksn in bksn_sets:
        bksn_members += mc.sets(bksn, q=True)
    if not bksn_members:
        raise RuntimeError('No BKSN or STATIC BKSN members')
    for member in bksn_members:
        kbt.update_item_vray_attr_from_asset(member, asset)


def add_to_BKSN(asset, name_pattern='msh_grp'):
    """
    Add To BKSN.

    Adds given items to the '#asset#_BKSN' selection set
    Note: This function creates the BKSN set first if it does not
    already exist.
    """
    bksn = selection_sets.create_pattern_set(
        name_pattern=name_pattern,
        set_name=kbt.get_bksn_name(asset), fill_existing=True)
    LOGGER.debug('bksn: {}'.format(bksn))


def add_type_to_BKSN(asset, item_type='mesh'):
    """
    Add To BKSN.

    Adds given items to the '#asset#_BKSN' selection set
    Note: This function creates the BKSN set first if it does not
    already exist.
    """
    bksn = selection_sets.create_type_set(
        item_type=item_type,
        set_name=kbt.get_bksn_name(asset), fill_existing=True)
    LOGGER.debug('bksn: {}'.format(bksn))
    return bksn


def add_type_to_static_bksn(asset, item_type='mesh'):
    bksn = selection_sets.create_type_set(
        item_type=item_type,
        set_name=kbt.get_static_bksn_name(asset), fill_existing=True)
    LOGGER.debug('bksn: {}'.format(bksn))
    return bksn


def tidy_asset(root_node):
    """Tidy Asset root node accoding to the pipe."""
    namespace = naming.get_namespaces_from_item(root_node)
    LOGGER.debug('namespace: {}'.format(namespace))

    asset, asset_id = namespace[0].split('_id')
    LOGGER.debug('{}asset: {}'.format(SPACE, asset))
    LOGGER.debug('{}asset_id: {}'.format(SPACE, asset_id))

    relatives = mc.listRelatives(root_node, p=True, fullPath=True)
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
        relatives = mc.listRelatives(id_grp, p=True, fullPath=True)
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
        if not mc.objExists(asset):
            LOGGER.debug('{}Creating id_grp {}'.format(SPACE, asset_grp))
            asset_grp = mc.createNode(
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
        if not mc.objExists(id_grp_long):
            LOGGER.debug('{}Creating id_grp {}'.format(SPACE, id_grp))
            id_grp_long = mc.createNode(
                'transform', name=id_grp, parent=asset_grp)
            LOGGER.debug('{}id_grp_long: {}'.format(SPACE, id_grp_long))
        LOGGER.debug('Parenting {} to {}...'.format(root_node, id_grp_long))
        mc.parent(root_node, id_grp_long)


# Scene tools
def sort_homonyms():
    typed_homonyms = naming.get_scene_homonyms(by_type=True)
    types_amount = len(typed_homonyms)
    sets = []
    homonyms = 0
    for item_type, items in typed_homonyms.iteritems():
        homonyms += len(items)
        set_name = '{}_homonyms_set'.format(item_type)
        if mc.objExists(set_name):
            mc.sets(clear=set_name)
            mc.sets(items, addElement=set_name)
        else:
            mc.sets(items, n=set_name)
        sets.append(set_name)
    if sets:
        message = (
            '{} items of {} different types have been found in the scene and '
            'sorted into the following sets:\n- {}\nPlease start by renaming '
            'the transform homonyms first.'.format(
                homonyms, types_amount, '\n- '.join(sets)))
    else:
        mc.delete(mc.ls('*homonyms_set'))
        message = ('Well Done!\nNo homonyms in the scene :)')
    return message
