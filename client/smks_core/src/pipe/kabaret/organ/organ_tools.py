import smks_core.src.maya.core.nodes.dag.hierarchy
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.selection.cmds import get_selection


FLOW = 'Organ'
SUFFIX = f'({FLOW})...'
ERROR_MESSAGE = f'Not implemented for {FLOW}'


def get_path_basename_from_task(task):
    return task.scene.path_basename()


def get_maya_task_name(task):
    return task.name()


def get_maya_task_path(task):
    return task.scene.path()


def get_facial_path_from_asset(asset):
    return asset.fx_setup.facial.get_direct_read_path()


def get_asset_type_name(asset):
    return asset.asset_type_name()


def get_project_from_asset(asset):
    return smks_core.src.maya.core.nodes.dag.hierarchy.parent


def get_project_name_from_asset(asset):
    project = get_project_from_asset(asset)
    return project.name()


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

    name_info = {'core_name': name_parts[-1],
                 'asset_name': None,
                 'asset_id': None}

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
    selected_items = get_selection(long_name=False)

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
