import logging
from smks_core.utils.maya import name
from . import lib


def get_best_item_candidate(
        saved_item_long=None,
        saved_asset_id=None,
        saved_asset_name=None,
        replace_asset=None,
        replace_id=None,
        use_short_name=True,
        ignore_namespace=False,
        on_selection_only=[]):

    logger = logging.getLogger('get_best_item_candidate')
    logger.setLevel(logging.INFO)

    # Print input arguments
    logger.debug('saved_item_long: {}'.format(saved_item_long))
    logger.debug('saved_asset_id: {}'.format(saved_asset_id))
    logger.debug('saved_asset_name: {}'.format(saved_asset_name))
    logger.debug('replace_asset: {}'.format(replace_asset))
    logger.debug('replace_id: {}'.format(replace_id))
    logger.debug('use_short_name: {}'.format(use_short_name))
    logger.debug('ignore_namespace: {}'.format(ignore_namespace))

    item_candidate = None

    # Get short name by keeping only last name particle
    saved_item_short = name.get_item_short_name(
        item=saved_item_long)
    logger.debug('saved_item_short: {}'.format(saved_item_short))

    # use_short_name argument
    if use_short_name:
        item_candidate = saved_item_short
    else:
        item_candidate = saved_item_long

    # split item_name to get namespace
    saved_namespaces = name.get_namespaces_from_item(
        item=saved_item_short)
    namespace = None
    if saved_namespaces:
        namespaces_amount = len(saved_namespaces)
        if namespaces_amount < 2:
            namespace = saved_namespaces[0]
        elif namespaces_amount < 3 and saved_namespaces[1] == lib.FACIAL_NS:
            namespace, facial = saved_namespaces
        elif namespaces_amount == 4 and saved_namespaces[0] in lib.MINUS_NS:
            asset_type, asset, id_particle, for_anim = saved_namespaces
        else:
            logger.warning(
                "Unexpected amount of namespaces ({})"
                .format(namespaces_amount))

    asset_name = saved_asset_name
    if replace_asset:
        asset_name = replace_asset

    asset_id = 'id{}'.format(saved_asset_id)
    if replace_id:
        asset_id = 'id{}'.format(replace_id)

    replace_namespace = '_'.join((asset_name, asset_id))

    # Define item_candidate
    if namespace:
        if namespace != replace_namespace:
            item_candidate = item_candidate.replace(
                namespace, replace_namespace)

            item_candidate = item_candidate.replace(
                saved_asset_name, replace_asset)

    logger.debug('item_candidate: {}'.format(item_candidate))

    # Get core_name from item_candidate
    item_core_name = name.get_core_name_from_item(item_candidate)
    logger.debug('item_core_name: {}'.format(item_core_name))

    # If argument ignore_namespace is True, return only core_name
    if item_core_name and ignore_namespace:
        return item_core_name

    if not item_candidate:
        raise NameError(
            'Unable to find any suitable item_candidate from {}'
            .format(saved_item_long))

    logger.debug('item_candidate: {}'.format(item_candidate))

    if on_selection_only:
        if item_candidate not in on_selection_only:
            logger.warning(
                'item_candidate: {} exists in the scene but is not part of '
                'current selection and will therefore be ignored.'
                .format(item_candidate))
            return None
    return item_candidate
