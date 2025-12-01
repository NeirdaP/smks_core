from pymel import core as pm

from smks_core.src.smks_utils.logging import LOGGER, SPACE
from smks_core.src.maya.core.nodes.dg.deformers.skin_clusters.utils import (
    get_single_influence_items)

# Local Relative Imports
from smks_core.src.pymel.core.nodes.skin_cluster_utils import get_skin_cluster


def skin_to_constraint(items):
    """
    Replace skinCluster with a single influence with parent and scale
    constraint.
    """
    import logging
    LOGGER.setLevel(logging.DEBUG)
    single_influenced_items = get_single_influence_items(items)
    for item, influence in single_influenced_items:
        # Get related SkinClusters names

        skinCluster = get_skin_cluster(item)
        LOGGER.debug("{}skinCluster: {}".format(SPACE, skinCluster))
        if skinCluster:
            LOGGER.debug(
                "{}Found {} skinClusters on item '{}'".format(
                    SPACE, skinCluster, item))
            # Delete skinClusters
            LOGGER.debug(
                "{}Deleting '{}'...".format(SPACE * 2, skinCluster))
            pm.delete(skinCluster)
            pm.skinCluster(item.getShape(), e=True, ub=True)

            # Replacing each skinCluster by two constraints
            for channel in ('t', 'r', 's', 'v'):
                if channel == 'v':
                    pm.setAttr(
                        '{}.{}'.format(item, channel), lock=False)
                else:
                    for axis in ('x', 'y', 'z'):
                        pm.setAttr(
                            '{}.{}{}'.format(item, channel, axis),
                            lock=False)

                pm.parentConstraint(influence, item, mo=True)
                pm.scaleConstraint(influence, item, mo=True)

    LOGGER.setLevel(logging.INFO)
    LOGGER.info("Successfully optimized '{}' skinClusters.".format(
        len(single_influenced_items)))
