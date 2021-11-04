from smks_core.utils.python import logging_tools
import maya.cmds as mc
from smks_core.utils.maya import skinning

SPACE = ' ' * 4


def get_single_influence_items(items):
    """Return a list of deformed by only one skin influence items."""
    single_influenced_items = skinning.get_single_influenced_items(items)
    if not single_influenced_items:
        message = "No single_influenced_item to optimize."
        LOGGER.error(message)
        raise IndexError(message)
    LOGGER.debug("Found '{}' single_influenced_items".format(len(
        single_influenced_items)))
    return single_influenced_items


def skin_to_constraint(items):
    """
    Replace skinCluster with a single influence with parent and scale
    constraint.
    """
    single_influenced_items = get_single_influence_items(items)

    for item, influence in single_influenced_items:
        # Get related SkinClusters names
        skinClusters = skinning.get_skin_cluster(item)
        LOGGER.debug("{}skinClusters: {}".format(SPACE, skinClusters))
        if skinClusters:
            LOGGER.debug(
                "{}Found {} skinClusters on item '{}'".format(
                    SPACE, len(skinClusters), item))
            for skinCluster in skinClusters:
                # Delete skinClusters
                LOGGER.debug(
                    "{}Deleting '{}'...".format(SPACE * 2, skinCluster))
                mc.delete(skinCluster)

                # Replacing each skinCluster by two constraints
                for channel in ('t', 'r', 's', 'v'):
                    if channel == 'v':
                        mc.setAttr(
                            '{}.{}'.format(item, channel), lock=False)
                    else:
                        for axis in ('x', 'y', 'z'):
                            mc.setAttr(
                                '{}.{}{}'.format(item, channel, axis),
                                lock=False)

                mc.parentConstraint(influence, item, mo=True)
                mc.scaleConstraint(influence, item, mo=True)

    LOGGER.info("Successfully optimized '{}' skinClusters.".format(
        len(single_influenced_items)))
