"""Tools Module."""
import getpass
import os
import logging
import maya.cmds as mc
from smks_core.utils.maya import attributes, scene, name
from smks_core.rigging import selection_sets
from . import lib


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


def get_current_project():
    """Return the currrent project from file name."""
    logging.debug('Getting current project...')
    current_project = get_project_from_scene()
    if current_project:
        logging.debug("current_project: '{}'".format(current_project))
    else:
        logging.warning(
            "Unable to find current_project from file name. !!")
    return current_project


def split_path(file_path):
    """
    split_path.

    Return a list of split path parts whatever separator has been provided.
    """
    split_parts = []
    for separator in ('/', '\\'):
        path_parts = file_path.split(separator)
        if len(path_parts) > len(split_parts):
            split_parts = list(path_parts)
    return split_parts


def check_file(file_path):
    """Return True if given file_apth exists of False otherwise."""
    return os.path.isfile(file_path)


# Scene Info
def get_scene_info(queried_part, path=None):
    """Query scene name infos (project or root_name)."""
    logging.debug('Queried part: {}'.format(queried_part))
    queriable_parts = (
        'root', 'project', 'asset_type', 'scene_type', 'file_path',
        'file_name', 'asset', 'version')
    logging.debug('queriable_parts: {}'.format(queriable_parts))
    if queried_part not in queriable_parts:
        raise NameError(
            "queried_part '{}' is not queriable.".format(queried_part))
    # -------------------------------------------------------------------------

    if not path:
        # Get scene_full_path -------------------------------------------------
        scene_full_path = scene.get_scene_full_path()
        if not scene_full_path:
            logging.warning("Current scene is untitled.")
            return ''
        logging.debug('scene_full_path: {}'.format(scene_full_path))
        # ----------------------------------------------------------------------
    else:
        if not os.path.isfile(path):
            RuntimeError("provided path \n'{}'\n does not exist!".format(path))
        scene_full_path = path
    logging.info('scene_full_path: {}'.format(scene_full_path))

    scene_parts = split_path(scene_full_path)
    logging.debug('scene_parts: {}'.format(scene_parts))

    file_path = '/'.join(scene_parts[:-1])
    logging.debug('file_path: {}'.format(file_path))

    # Check Root Name ---------------------------------------------------------
    expected_root_names = ['PROJECTS', 'KABARET_PROJECTS']
    if not scene_parts:
        return ''
    logging.debug('scene_parts[1]: {}'.format(scene_parts[1]))
    if scene_parts[1] not in expected_root_names:
        raise NameError(
            "scene_parts[1] {} is not in expected_root_names {}"
            .format(scene_parts[1], expected_root_names))
    # -------------------------------------------------------------------------
    project = scene_parts[2]

    asset_type = scene_parts[6]

    scene_type = scene_parts[-2]
    logging.debug("scene_type: '{}'".format(scene_type))

    file_name = scene_parts[-1]

    # Get Core file name ------------------------------------------------------
    core_file_name = file_name.split('.')[0]
    logging.debug("core_file_name: '{}'".format(core_file_name))
    # -------------------------------------------------------------------------

    # Get Version -------------------------------------------------------------
    version = ''
    version_parts = core_file_name.split('=')
    logging.debug('version_parts: {}'.format(version_parts))
    # -------------------------------------------------------------------------

    if version_parts:
        no_version_core_name = version_parts[-1]

        logging.debug('no_version_core_name: {}'.format(no_version_core_name))
        if len(version_parts) > 1:
            version = version_parts[0]

    logging.debug("version: '{}'".format(version))
    # -------------------------------------------------------------------------

    core_fn_parts = no_version_core_name.split('_')
    asset = ''

    logging.debug('core_fn_parts[-1]: {}'.format(core_fn_parts[-1]))
    logging.debug('core_fn_parts[-2]: {}'.format(core_fn_parts[-2]))

    if core_fn_parts[-1] == 'anim' and core_fn_parts[-2] == 'for':
        del core_fn_parts[-1]
        del core_fn_parts[-1]
    elif core_fn_parts[-1] in ('mod', 'setup', 'facial'):
        del core_fn_parts[-1]

    asset = '_'.join(core_fn_parts)

    logging.debug('asset: {}'.format(asset))

    root_project_path = os.path.join(
        scene_parts[0], os.path.sep, scene_parts[1])
    if queried_part == 'root':
        return root_project_path
    elif queried_part == 'project':
        return project
    elif queried_part == 'scene_type':
        return scene_type
    elif queried_part == 'asset':
        return asset
    elif queried_part == 'asset_type':
        return asset_type
    elif queried_part == 'file_path':
        return file_path
    elif queried_part == 'file_name':
        return file_name


def get_project_from_scene():
    """Return project example: P:/KABARET_PROJECTS."""
    project = get_scene_info('project')
    return project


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
        scene.mPrint(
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

            scene.mPrint("Unable to get asset name from {}.".format(item))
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
    logging.info('Getting bksn_name from scene info...')
    asset = get_scene_info('asset')
    logging.info('{}asset: {}'.format(SPACE, asset))

    bksn_name = '_'.join((asset, 'BKSN'))
    logging.info('{}bksn_name: {}'.format(SPACE, bksn_name))
    return bksn_name


def get_static_bksn_name():
    """Return STATIC BKSN Name."""
    # get asset$
    logging.info('Getting bksn_name from scene info...')
    asset = get_scene_info('asset')
    logging.info('{}asset: {}'.format(SPACE, asset))

    bksn_name = '_'.join((asset, 'BKSN', 'STATIC'))
    logging.info('{}bksn_name: {}'.format(SPACE, bksn_name))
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
    logging.info('bksn: {}'.format(bksn))


def add_type_to_BKSN(item_type='mesh'):
    """
    Add To BKSN.

    Adds given items to the '#asset#_BKSN' selection set
    Note: This function creates the BKSN set first if it does not
    already exist.
    """
    bksn = selection_sets.create_type_set(
        item_type=item_type, set_name=get_bksn_name(), fill_existing=True)
    logging.info('bksn: {}'.format(bksn))
    return bksn


def add_type_to_static_bksn(item_type='mesh'):
    bksn = selection_sets.create_type_set(
        item_type=item_type,
        set_name=get_static_bksn_name(), fill_existing=True)
    logging.info('bksn: {}'.format(bksn))
    return bksn


def get_away_file_path():
    """Get Away File Path."""
    return os.path.join(
        get_scene_info('root'), get_scene_info('project'), 'AWAY')


def get_user_file_path():
    """Get User File Path."""
    current_user = getpass.getuser()
    return os.path.join(get_away_file_path(), 'Users', current_user)


def get_skin_file_path(item):
    """Get Skin Fil Path."""
    asset = get_scene_info('asset')
    return os.path.join(
        get_user_file_path(),
        asset,
        'skin_export',
        '{}_skin_export.ma'.format(item))


def get_shapes_file_path(scene_type):
    """Get shapes file path."""
    asset = get_scene_info('asset')
    return os.path.join(
        get_user_file_path(),
        asset,
        'shapes_data',
        '{}_shapes_data_export.json'.format(scene_type))


def get_default_file_path(scene_type, version='VALID', item=None):
    """Get DEfault Fil Path."""
    # get current scene path --------------------------------------------------
    current_file_path = get_scene_info('file_path')
    logging.info('current_file_path: {}'.format(current_file_path))
    # -------------------------------------------------------------------------

    # get current_scene_type --------------------------------------------------
    current_scene_type = get_scene_info('scene_type')
    logging.info('current_scene_type: {}'.format(current_scene_type))
    # -------------------------------------------------------------------------

    # get current_file_name ---------------------------------------------------
    current_file_name = get_scene_info('file_name')
    logging.info('current_file_name: {}'.format(current_file_name))
    # -------------------------------------------------------------------------

    if current_scene_type == scene_type:
        return current_file_path
    elif scene_type == 'skin':
        return get_skin_file_path(item)
    elif scene_type == 'shapes':
        return get_shapes_file_path(current_scene_type)

    # get file_path -----------------------------------------------------------
    file_path = current_file_path.replace(current_scene_type, scene_type)
    logging.info('file_path: {}'.format(file_path))
    # -------------------------------------------------------------------------

    # get file_name -----------------------------------------------------------
    file_name = current_file_name.replace(current_scene_type, scene_type)
    if version:
        valid_prefix = '{}='.format(version)
    if valid_prefix not in file_name:
        file_name = '{}{}'.format(valid_prefix, file_name)
    logging.info('file_name: {}'.format(file_name))
    # -------------------------------------------------------------------------

    # Compute full_name -------------------------------------------------------
    # full_path = os.path.join(file_path, file_name)
    full_path = '/'.join([file_path, file_name])
    logging.info('full_path: {}'.format(full_path))
    # -------------------------------------------------------------------------

    return full_path


def check_file_exists(file_path):
    """Check if file exists."""
    return os.path.isfile(file_path)


def get_vray_attr_value(asset, add_username=False):
    values = ['{}=sel'.format(asset), ]
    if add_username:
        values.insert(0, 'USERNAME={}'.format(asset))
    logging.info('values: {}'.format(values))
    return ';'.join(values)


def update_vray_attr(item, asset='', add_username=False):
    """Update item's Vray Attribute."""
    # Get  attr full name
    attr = lib.VRAY_ATTR
    vray_user_attr = '{}.{}'.format(item, attr)

    # Update
    logging.debug("Updating vray_user_attr: '{}'...".format(vray_user_attr))
    value = get_vray_attr_value(asset=asset, add_username=add_username)
    logging.info('value: {}'.format(value))
    attributes.update_attr(vray_user_attr, value)
    return vray_user_attr


def update_vray_attr_from_asset():
    """Update Vray user attribute from current asset."""
    asset = get_scene_info('asset').split('=')[-1]
    bksn_members = mc.sets('{}_BKSN'.format(asset), q=True)
    for member in bksn_members:
        update_vray_attr(member, asset=asset)


def get_asset_file_path(
        asset_name,
        drive='P:',
        project='current',
        asset_type='same',
        version='VALID'):
    """Return a file path from a given asset name."""
    if project == 'current':
        project = get_project_from_scene()

    if asset_type == 'same':
        asset_type = get_scene_info('asset_type')

    return os.path.join(
        drive,
        os.path.sep,
        'KABARET_PROJECTS',
        project,
        'WORK',
        'banks',
        'Bank',
        asset_type,
        asset_name,
        'shad_anim',
        '{}={}_for_anim.ma'.format(version, asset_name),
    )


def tidy_asset(root_node):
    """Tidy Asset root node accoding to the pipe."""
    namespace = name.get_namespaces_from_item(root_node)
    logging.info('namespace: {}'.format(namespace))

    asset, asset_id = namespace[0].split('_id')
    logging.info('{}asset: {}'.format(SPACE, asset))
    logging.info('{}asset_id: {}'.format(SPACE, asset_id))

    relatives = mc.listRelatives(root_node, p=True, fullPath=True)
    if relatives:
        id_grp = relatives[0]
    else:
        id_grp = ''

    logging.info('{}id_grp: {}'.format(SPACE, id_grp))
    id_group_short = id_grp.split('|')[-1]
    logging.info('{}id_group_short: {}'.format(SPACE * 2, id_group_short))

    update_id_grp = False
    if asset_id not in id_group_short:
        logging.info(
            '{}Wrong id_grp {} detected!'.format(SPACE * 3, id_grp))
        update_id_grp = True
    else:
        logging.info('{}id_grp {} is OK'.format(
            SPACE * 3, id_grp))

    if id_grp:
        relatives = mc.listRelatives(id_grp, p=True, fullPath=True)
        if relatives:
            asset_grp = relatives[0]
        else:
            asset_grp = ''
    else:
        asset_grp = ''
    logging.info('{}asset_grp: {}'.format(SPACE, asset_grp))
    asset_grp_short = asset_grp.split('|')[-1]
    logging.info('{}asset_grp_short: {}'.format(SPACE * 2, asset_grp_short))

    update_asset_grp = False
    if asset not in asset_grp_short:
        logging.info('{}Wrong asset_grp {} detected!'.format(
            SPACE * 3, asset_grp))
        update_id_grp = True
        update_asset_grp = True
    else:
        logging.info('{}asset_grp {} is OK'.format(SPACE * 3, asset_grp))

    if update_asset_grp:
        logging.info('Updating asset_grp...')
        if not mc.objExists(asset):
            logging.info('{}Creating id_grp {}'.format(SPACE, asset_grp))
            asset_grp = mc.createNode(
                'transform', name=asset, parent='Char')
            logging.info('{}asset_grp: {}'.format(SPACE, asset_grp))
        else:
            asset_grp = asset

    if update_id_grp:
        logging.info('Updating id_grp...')
        id_grp = 'id{}'.format(asset_id)
        logging.info('{}id_grp: {}'.format(SPACE, id_grp))
        id_grp_long = '|'.join([asset_grp, id_grp])
        logging.info('{}id_grp_long: {}'.format(SPACE, id_grp_long))
        logging.info('Updating id_grp {}...'.format(id_grp))
        if not mc.objExists(id_grp_long):
            logging.info('{}Creating id_grp {}'.format(SPACE, id_grp))
            id_grp_long = mc.createNode(
                'transform', name=id_grp, parent=asset_grp)
            logging.info('{}id_grp_long: {}'.format(SPACE, id_grp_long))
        logging.info('Parenting {} to {}...'.format(root_node, id_grp_long))
        mc.parent(root_node, id_grp_long)
