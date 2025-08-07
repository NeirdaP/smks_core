from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.naming.utils import (get_item_short_name,
                                                   get_namespaces_from_item,
                                                   get_core_name_from_item, )
from smks_core.src.pipe.config import FACIAL_NS, MINUS_NS


def get_best_item_candidate(saved_item_long=None, saved_asset_id=None,
                            saved_asset_name=None, replace_asset=None,
                            replace_id=None, use_short_name=True,
                            ignore_namespace=False, on_selection_only=()):

    logger = LOGGER.getLogger("smks_core.pipe")

    # Print input arguments
    logger.debug(f'saved_item_long: {saved_item_long}')
    logger.debug(f'saved_asset_id: {saved_asset_id}')
    logger.debug(f'saved_asset_name: {saved_asset_name}')
    logger.debug(f'replace_asset: {replace_asset}')
    logger.debug(f'replace_id: {replace_id}')
    logger.debug(f'use_short_name: {use_short_name}')
    logger.debug(f'ignore_namespace: {ignore_namespace}')

    # Get short name by keeping only last name particle
    saved_item_short = get_item_short_name(item=saved_item_long)
    logger.debug(f'saved_item_short: {saved_item_short}')

    # use_short_name argument
    item_candidate = saved_item_short if use_short_name else saved_item_long

    # split item_name to get namespace
    saved_namespaces = get_namespaces_from_item(item=saved_item_short)
    namespace = None
    if saved_namespaces:
        namespaces_amount = len(saved_namespaces)
        if namespaces_amount < 2:
            namespace = saved_namespaces[0]
        elif namespaces_amount < 3 and saved_namespaces[1] == FACIAL_NS:
            namespace, facial = saved_namespaces
        elif namespaces_amount == 4 and saved_namespaces[0] in MINUS_NS:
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
            item_candidate = item_candidate.replace(namespace,
                                                    replace_namespace)
            item_candidate = item_candidate.replace(saved_asset_name,
                                                    replace_asset)
    logger.debug(f'item_candidate: {item_candidate}')

    # Get core_name from item_candidate
    item_core_name = get_core_name_from_item(item_candidate)
    logger.debug(f'item_core_name: {item_core_name}')

    # If argument ignore_namespace is True, return only core_name
    if item_core_name and ignore_namespace:
        return item_core_name

    if not item_candidate:
        raise NameError(f'Unable to find any suitable item_candidate from '
                        f'{saved_item_long}')

    logger.debug(f'item_candidate: {item_candidate}')

    if on_selection_only:
        if item_candidate not in on_selection_only:
            logger.warning(f'item_candidate: {item_candidate} exists in the '
                           f'scene but is not part of current selection and '
                           f'will therefore be ignored.')
            return None
    return item_candidate
