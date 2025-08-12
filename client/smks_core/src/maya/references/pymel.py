from pymel import core as pm

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.references import get_missing_targets


def node_is_referenced(node):
    """
    :return: True is input node is referenced, and False otherwise
    :rtype: bool
    """
    LOGGER.info('Checking if node {} is referenced...'.format(node))
    result = pm.referenceQuery(node, isNodeReferenced=True)
    LOGGER.info('result: {}'.format(result))
    return result


def change_missing_targets(reference_node, old_namespace, new_namespace, check_target=False):
    """
    Example:
    from smks_core.utils.maya.references import get_missing_targets, change_missing_targets
    ref_node = 'quickosQ102Naruto_id1RN'
    #print(get_missing_targets(ref_node))
    change_missing_targets(ref_node, 'quickosQ102Naruto_id1:Quickos_id1:', 'quickosQ102Naruto_id1:quickos_id1:', check_target=True)

    Args:
        reference_node:
        old_namespace:
        new_namespace:
        check_target:

    Returns:

    """
    missing_targets = get_missing_targets(reference_node)
    failed = set()
    for target_name_parts in missing_targets:
        target = target_name_parts[-1]
        old_target = f'{old_namespace}{target}'
        new_target = f'{new_namespace}{target}'
        if check_target:
            try:
                pm.PyNode(new_target)
                failed.add(new_target)
            except Exception as e:
                LOGGER.warning(str(e))
        pm.referenceEdit(reference_node, changeEditTarget=(old_target, new_target))
    pm.referenceEdit(reference_node, applyFailedEdits=True)

    LOGGER.info(f'{len(failed)} failed during change.')
    for fail in failed:
        LOGGER.info(f'    - {fail}')
