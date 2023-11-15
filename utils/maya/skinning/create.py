import pymel.core as pm
from smks_core.logging import LOGGER, Indent
from smks_core.exceptions import MissingInfluenceError, MissingInfluencesError
from ..pymel_tools import get_pymel_item


def create_skin_cluster(item, joints, name='', ignore_missing=False, indent=0,
                        **kwargs):
    """
    Create a new skinCluster node with given joints as influences.
    :param item: transform of a deformable shaped item (Mesh, NurbsCurve,
    Lattice, etc...).
    :type item: pm.nt.Transform
    :param joints: influences for the new skinCluster
    :type joints: list, tuple
    :param name: name of the new skinCluster node. If empty, an automatic
    name will be defined from item's name.
    :type name: str
    :param ignore_missing: False to raise an error when an influence is
    missing, True, to create the skinCluster without missing_influences (may
    cause inaccurate result).
    :type ignore_missing: bool
    :param indent: logging indent level
    :type indent: int
    :param kwargs: optional keyword arguments.
    :type kwargs: dict
    :return: new skinCluster node.
    :rtype: pm.SkinCluster
    :raises:
        MissingInfluenceError: if some of the given joints names do not exist
        or are not unique.
    """
    ind = Indent(indent)
    item = get_pymel_item(item)
    LOGGER.debug(f"{ind.nt()}Creating skinCluster...")
    LOGGER.debug(f'{ind.nt(1)}source_influences: {joints}')
    LOGGER.debug(f'{ind.nt(1)}destination_geo: {item}')

    skin_influences = []
    ignored_influences = []
    missing_influences = []
    for jnt in joints:
        try:
            skin_influences.append(get_pymel_item(jnt))
        except pm.MayaNodeError as e:
            if ignore_missing:
                LOGGER.warning(str(e))
                ignored_influences.append(jnt)
            else:
                LOGGER.error(str(e))
                missing_influences.append(jnt)
    if missing_influences:
        LOGGER.error('missing influences:')
        for influence in missing_influences:
            LOGGER.error(f'    - {influence}')
        raise MissingInfluencesError(missing_influences)

    if not name:
        name = f'{item.nodeName()}_skinCluster'

    pm.select(clear=True)
    LOGGER.debug(f'skin_influences: {skin_influences}')
    LOGGER.debug(f"pm.skinCluster({[j.name() for j in skin_influences]}, "
                f"'{item}', tsb=True, name='{name}', **{kwargs})")
    if not skin_influences:
        raise MissingInfluenceError(f'Expected at least 1 joint to create a new'
                                    f' skinCluster \'{name}\', got {joints}.')
    skin_cluster = pm.skinCluster(skin_influences, item, tsb=True, name=name,
                                  **kwargs)

    LOGGER.debug(f'Created sinCluster node: {skin_cluster}')
    if ignored_influences:
        LOGGER.warning(f'{len(ignored_influences)}/{len(joints)} missing '
                       f'influences have been ignored when creating '
                       f'{skin_cluster}.')
    return skin_cluster
