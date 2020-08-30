import logging
import maya.cmds
from smks_core.utils.maya import skin

SPACE = ' ' * 4


def get_single_influence_items(items):
    single_influenced_items = skin.get_single_influenced_items(items)
    if not single_influenced_items:
        message = "No single_influenced_item to optimize."
        logging.error(message)
        raise IndexError(message)
    logging.debug(
        "Found '{}' single_influenced_items".format(
            len(single_influenced_items)))
    return single_influenced_items


def skin_to_constraint(items):
    single_influenced_items = get_single_influence_items(items)

    for item, influence in single_influenced_items:
        # Get related SkinClusters names
        skinClusters = skin.get_relatedSkinClusters(item)
        logging.debug("{}skinClusters: {}".format(SPACE, skinClusters))
        if skinClusters:
            logging.debug(
                "{}Found {} skinClusters on item '{}'".format(
                    SPACE, len(skinClusters), item))
            for skinCluster in skinClusters:
                # Delete skinClusters
                logging.debug(
                    "{}Deleting '{}'...".format(SPACE * 2, skinCluster))
                maya.cmds.delete(skinCluster)

                # Replacing each skinCluster by two constraints
                for channel in ('t', 'r', 's', 'v'):
                    if channel == 'v':
                        maya.cmds.setAttr(
                            '{}.{}'.format(item, channel), lock=False)
                    else:
                        for axis in ('x', 'y', 'z'):
                            maya.cmds.setAttr(
                                '{}.{}{}'.format(item, channel, axis),
                                lock=False)

                maya.cmds.parentConstraint(influence, item, mo=True)
                maya.cmds.scaleConstraint(influence, item, mo=True)

    logging.info(
        "Successfully optimized '{}' skinClusters.".format(
            len(single_influenced_items)))
