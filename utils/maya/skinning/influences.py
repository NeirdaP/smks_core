import pymel.core as pm
from smks_core.logging import LOGGER, SPACE
from .get import get_skin_cluster


def remove_unused_influences(item, target_influences=[]):
    """
    removeUnusedInfluences from given skin_cluster.
    The MEL version runs slowly, over every influence one at a time.

    :param item:
    :type item:
    :param target_influences:
    :type target_influences:
    :return:
    :rtype:
    """
    """
    :param skin_cluster: maya skinCluster node name (str, pm.nt.SkinCluster)
    :param: target_influences (optional) allows to look for unused influences
     only in this list instead of all the skin cluster's influences
    :return: list of removed influences
    :rtype: list
    """
    skin_cluster = get_skin_cluster(item)
    all_influences = pm.skinCluster(skin_cluster, q=True, inf=True)
    weighted_influences = pm.skinCluster(skin_cluster, q=True, wi=True)
    unused_influences = [
        inf for inf in all_influences if inf not in weighted_influences]
    if target_influences:
        unused_influences = [
            inf for inf in all_influences
            if inf in target_influences
            if inf not in weighted_influences
        ]
    LOGGER.info('{}/{} influences appear to be unused.'.format(
        len(unused_influences), len(all_influences)))
    LOGGER.info('unused_influences')
    for influence in unused_influences:
        LOGGER.info('{}- {}'.format(SPACE, influence))
    pm.skinCluster(skin_cluster, e=True, removeInfluence=unused_influences)
    LOGGER.info('Removed {} unused influences.'.format(
        len(unused_influences)))
    return unused_influences
