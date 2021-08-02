"""Tools Module."""
import getpass
import logging
import maya.cmds as mc
import pymel.core as pm
from smks_core.utils.maya import attributes
from smks_core.utils.maya import scene
from smks_core.utils.maya import naming
from smks_core.rigging import selection_sets
from . import lib, path_tools


SPACE = ' ' * 4


def get_current_user():
    """Return the current user using getpass.getuser()."""
    current_user = getpass.getuser()
    if current_user:
        logging.debug("current_user: '{}'".format(current_user))
    else:
        logging.warning(
            "Can't get any current user name from getpass.getuser().")
    return current_user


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

    logging.debug('Start()...')

    name_parts = item.split(':')
    name_parts_amount = len(name_parts)

    name_info = {
        'core_name': name_parts[-1],
        'asset_name': None,
        'asset_id': None
    }

    logging.debug('Looking for namespace_pattern...')
    # Pattern 1 ( RKB ) or 2 ( TFOU ) ...
    if name_parts_amount > 1 and name_parts_amount < 4:

        # Define namespace
        if name_parts_amount == 2:
            namespace, core_name = name_parts
        elif name_parts_amount == 3:
            namespace, facial, core_name = name_parts
        logging.debug('namespace: {}'.format(namespace))

        # Split namespace
        namespace_parts = namespace.split('_')
        namespace_parts_amount = len(namespace_parts)

        # Pattern 1 ( RKB ) a or b...
        if namespace_parts[0] == 'CHR' and \
                namespace_parts[1] in ('HER', 'ENM'):
            logging.debug('Pattern 1 ( RKB )')

            # Pattern 1.a  [ CHR_ENM_name_rig_id ]
            if namespace_parts_amount == 5 and namespace_parts[3] == 'rig':
                logging.debug('Pattern 1.a')

                name_info['asset_name'] = namespace_parts[2]
                name_info['asset_id'] = namespace_parts[4]

            # Pattern 1.b  [ CHR_HER_ANG_name_rig_id ]
            elif \
                    namespace_parts_amount == 6 and\
                    namespace_parts[2] == 'ANG' and\
                    namespace_parts[4] == 'rig':
                logging.debug('Pattern 1.b')

                name_info['asset_name'] = namespace_parts[4]
                name_info['asset_id'] = namespace_parts[5]

        # Pattern 2 (TFOU)  [ name_id ]
        elif name_parts_amount > 1 and name_parts_amount < 4 and\
                '_id' in name_parts[0]:
            logging.debug("Pattern 2: ('Asset Name'_id#)")

            if 'id' in namespace_parts[-1]:
                name_info['asset_name'] = '_'.join(namespace_parts[:-1])
                name_info['asset_id'] = namespace_parts[-1].replace('id', '')

    # Pattern 3  ( MINUS )  [ chars:name:id:for_anim ]
    elif \
            name_parts_amount == 5 and\
            name_parts[0] in ('CHARS', 'CAMS') and\
            'id' in name_parts[2] and\
            name_parts[3] == 'ForAnim':
        logging.debug('Pattern 3  ( MINUS )')

        name_info['asset_name'] = name_parts[1]
        name_info['asset_id'] = name_parts[2]

    # Default
    else:
        logging.debug('Failed to identify namespace_pattern.')
        raise RuntimeError(
            'Unable to identify any namespace_pattern from selection')

    if not name_info:
        raise RuntimeError('name_info corrupted: {}'.format(name_info))

    logging.debug('name_info: {}'.format(name_info))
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
        logging.debug('name_parts: {}'.format(name_parts))

        asset_name = name_parts.get('asset_name', None)
        asset_id = name_parts.get('asset_id', None)
        core_name = name_parts.get('core_name', None)

        if not asset_name or not asset_id or not core_name:
            logging.debug('asset_name: {}'.format(asset_name))
            logging.debug('asset_id: {}'.format(asset_id))
            logging.debug('core_name: {}'.format(core_name))
            logging.debug("Unable to get asset name from {}.".format(item))
        else:
            if asset_name not in asset_names:
                asset_names.append(asset_name)
                asset_ids.append(asset_id)

    if get_ids:
        return asset_ids
    else:
        return asset_names


def get_bksn_name():
    """Return BKSN Name."""
    # get asset$
    logging.debug('Getting bksn_name from scene info...')
    asset = path_tools.get_scene_info('asset')
    logging.debug('{}asset: {}'.format(SPACE, asset))

    bksn_name = '_'.join((asset, 'BKSN'))
    logging.debug('{}bksn_name: {}'.format(SPACE, bksn_name))
    return bksn_name


def get_static_bksn_name():
    """Return STATIC BKSN Name."""
    # get asset$
    logging.debug('Getting bksn_name from scene info...')
    asset = path_tools.get_scene_info('asset')
    logging.debug('{}asset: {}'.format(SPACE, asset))

    bksn_name = '_'.join((asset, 'BKSN', 'STATIC'))
    logging.debug('{}bksn_name: {}'.format(SPACE, bksn_name))
    return bksn_name


def add_to_BKSN(name_pattern='msh_grp'):
    """
    Add To BKSN.

    Adds given items to the '#asset#_BKSN' selection set
    Note: This function creates the BKSN set first if it does not
    already exist.
    """
    bksn = selection_sets.create_pattern_set(
        name_pattern=name_pattern,
        set_name=get_bksn_name(), fill_existing=True)
    logging.debug('bksn: {}'.format(bksn))


def add_type_to_BKSN(item_type='mesh'):
    """
    Add To BKSN.

    Adds given items to the '#asset#_BKSN' selection set
    Note: This function creates the BKSN set first if it does not
    already exist.
    """
    bksn = selection_sets.create_type_set(
        item_type=item_type, set_name=get_bksn_name(), fill_existing=True)
    logging.debug('bksn: {}'.format(bksn))
    return bksn


def add_type_to_static_bksn(item_type='mesh'):
    bksn = selection_sets.create_type_set(
        item_type=item_type,
        set_name=get_static_bksn_name(), fill_existing=True)
    logging.debug('bksn: {}'.format(bksn))
    return bksn


def compute_vray_attr_value(asset_name, asset_type):
    values = [
        'ASSETNAME={}'.format(asset_name),
        'TYPENAME={}'.format(asset_type),
        '{}=sel'.format(asset_name),
    ]
    logging.debug('values: {}'.format(values))
    return ';'.join(values)


def get_item_vray_user_attr(item):
    attr = lib.VRAY_ATTR
    item_vray_user_attr = pm.Attribute('{}.{}'.format(item, attr))
    return item_vray_user_attr


def update_vray_attr(item, asset_name='', asset_type=''):
    """Update item's Vray Attribute."""
    # Get  attr full name
    vray_user_attr = get_item_vray_user_attr(item)

    # Update
    logging.debug("Updating vray_user_attr: '{}'...".format(vray_user_attr))
    value = compute_vray_attr_value(
        asset_name=asset_name, asset_type=asset_type)
    logging.debug('value: {}'.format(value))
    attributes.update_attr(vray_user_attr, value)
    return vray_user_attr


def get_vray_attr_value(item):
    vray_attr = get_item_vray_user_attr(item)
    return vray_attr.get()


def update_vray_attr_sub_value(item, searched_key, new_value):
    vray_user_attr = get_item_vray_user_attr(item)
    previous_value = get_vray_attr_value(item)
    logging.info('previous_value: {}'.format(previous_value))
    sub_values = previous_value.split(';')
    new_value = ''
    for i, sub_value in enumerate(sub_values):
        logging.info('{}- {}'.format(SPACE, sub_value))
        key, value = sub_value.split('=')
        if key == searched_key:
            sub_values[i] = '{}={}'.format(key, new_value)
        else:
            sub_value
    logging.info('new_value: {}'.format(new_value))
    if previous_value == new_value:
        logging.warning('previous and new values are identical!')

    attributes.update_attr(vray_user_attr, new_value)


def update_vray_attr_from_asset(item):
    """
    Update or Add Vray user attribute on every member of the <ASSET>_BKSN with
    value:
    'ASSETNAME={asset_name}', 'TYPENAME={asset_type}', '{asset_name}=sel'
    """
    logging.info('Updating vrayUserAttr on {}...'.format(item))
    asset_name = path_tools.get_scene_info('asset').split('=')[-1]
    asset_type = path_tools.get_scene_info('asset_type').split('=')[-1]
    update_vray_attr(item, asset_name=asset_name, asset_type=asset_type)


def update_bksn_members_vray_attr_from_asset():
    asset_name = path_tools.get_scene_info('asset').split('=')[-1]
    core_name = '{}_BKSN'.format(asset_name)
    bksn_sets = mc.ls(
        core_name, '{}_STATIC'.format(core_name), type='objectSet')
    bksn_members = []
    for bksn in bksn_sets:
        bksn_members += mc.sets(bksn, q=True)
    if not bksn_members:
        raise RuntimeError('No BKSN or STATIC BKSN members')
    for member in bksn_members:
        update_vray_attr_from_asset(member)


def tidy_asset(root_node):
    """Tidy Asset root node accoding to the pipe."""
    namespace = naming.get_namespaces_from_item(root_node)
    logging.debug('namespace: {}'.format(namespace))

    asset, asset_id = namespace[0].split('_id')
    logging.debug('{}asset: {}'.format(SPACE, asset))
    logging.debug('{}asset_id: {}'.format(SPACE, asset_id))

    relatives = mc.listRelatives(root_node, p=True, fullPath=True)
    if relatives:
        id_grp = relatives[0]
    else:
        id_grp = ''

    logging.debug('{}id_grp: {}'.format(SPACE, id_grp))
    id_group_short = id_grp.split('|')[-1]
    logging.debug('{}id_group_short: {}'.format(SPACE * 2, id_group_short))

    update_id_grp = False
    if asset_id not in id_group_short:
        logging.debug(
            '{}Wrong id_grp {} detected!'.format(SPACE * 3, id_grp))
        update_id_grp = True
    else:
        logging.debug('{}id_grp {} is OK'.format(
            SPACE * 3, id_grp))

    if id_grp:
        relatives = mc.listRelatives(id_grp, p=True, fullPath=True)
        if relatives:
            asset_grp = relatives[0]
        else:
            asset_grp = ''
    else:
        asset_grp = ''
    logging.debug('{}asset_grp: {}'.format(SPACE, asset_grp))
    asset_grp_short = asset_grp.split('|')[-1]
    logging.debug('{}asset_grp_short: {}'.format(SPACE * 2, asset_grp_short))

    update_asset_grp = False
    if asset not in asset_grp_short:
        logging.debug('{}Wrong asset_grp {} detected!'.format(
            SPACE * 3, asset_grp))
        update_id_grp = True
        update_asset_grp = True
    else:
        logging.debug('{}asset_grp {} is OK'.format(SPACE * 3, asset_grp))

    if update_asset_grp:
        logging.debug('Updating asset_grp...')
        if not mc.objExists(asset):
            logging.debug('{}Creating id_grp {}'.format(SPACE, asset_grp))
            asset_grp = mc.createNode(
                'transform', name=asset, parent='Char')
            logging.debug('{}asset_grp: {}'.format(SPACE, asset_grp))
        else:
            asset_grp = asset

    if update_id_grp:
        logging.debug('Updating id_grp...')
        id_grp = 'id{}'.format(asset_id)
        logging.debug('{}id_grp: {}'.format(SPACE, id_grp))
        id_grp_long = '|'.join([asset_grp, id_grp])
        logging.debug('{}id_grp_long: {}'.format(SPACE, id_grp_long))
        logging.debug('Updating id_grp {}...'.format(id_grp))
        if not mc.objExists(id_grp_long):
            logging.debug('{}Creating id_grp {}'.format(SPACE, id_grp))
            id_grp_long = mc.createNode(
                'transform', name=id_grp, parent=asset_grp)
            logging.debug('{}id_grp_long: {}'.format(SPACE, id_grp_long))
        logging.debug('Parenting {} to {}...'.format(root_node, id_grp_long))
        mc.parent(root_node, id_grp_long)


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
