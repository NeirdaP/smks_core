import pymel.core as pm
from smks_core.logging import LOGGER, SPACE
from ..pymel_tools import get_pymel_item


def create_skin_cluster(item, joints, name='', kwargs={}, indent=0):
    item = get_pymel_item(item)
    LOGGER.info("{}Creating skinCluster...".format(SPACE * (0 + indent)))
    LOGGER.info('{}source_influences: {}'.format(
        SPACE * (1 + indent), joints))
    LOGGER.info('{}destination_geo: {}'.format(SPACE * (1 + indent), item))

    joints = [get_pymel_item(jnt) for jnt in joints]

    if not name:
        name = '{}_skinCluster'.format(item.nodeName())

    pm.select(clear=True)

    LOGGER.info(
        "pm.skinCluster({}, '{}', tsb=True, name='{}', **{})".format(
            [j.name() for j in joints], item, name, kwargs))

    skin_cluster = pm.skinCluster(
        joints, item, tsb=True, name=name, **kwargs)

    LOGGER.info('Created sinCluster node: {}'.format(skin_cluster))
    return skin_cluster
