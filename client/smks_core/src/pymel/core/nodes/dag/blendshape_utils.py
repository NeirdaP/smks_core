from __future__ import annotations

from pymel import core as pm

from smks_core.src.maya.core.nodes.blendshape_utils import \
    set_blendshape_weight
from smks_core.src.maya.core.nodes.dg import MayaDgType
from smks_core.src.maya.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.src.maya.naming_conventions.utils import check_convention
from smks_core.src.smks_utils.logging import SPACE, LOGGER


def add_input_blendshape(target_geo, base_geo, front_of_chain=True, prefix='',
                         topology_check=False, naming_convention=None,
                         blendshape_weight=1):
    """
    Add last selected item as blendshape target of every other selected item.
    """

    if naming_convention is None:
        naming_convention = DEFAULT_NAMING_CONVENTION
    check_convention(naming_convention)

    # target_geo = pm.PyNode(target_geo)
    if not pm.objExists(target_geo):
        raise RuntimeError(f'Expected a target_geo, got: {target_geo}.')

    # base_geo = pm.PyNode(base_geo)
    if not pm.objExists(base_geo):
        raise RuntimeError(f'Expected a base_geo, got: {base_geo}.')

    if type(target_geo) != type(base_geo):
        raise TypeError(
            f'Unable to connect items of different types:\n'
            f'{SPACE}target_shape: \'{target_geo}\' ({target_geo.type()})\n'
            f'{SPACE}initial_base_shape: \'{base_geo}\' ({base_geo.type()})')

    LOGGER.debug(f'prefix: {prefix}')
    LOGGER.debug(f'base_geo.nodeName: {base_geo.nodeName(stripNamespace=True)}')

    bs_node_name = naming_convention.compute_name(
        f'{prefix}{base_geo.nodeName(stripNamespace=True)}',
            MayaDgType.BLENDSHAPE)
    LOGGER.debug(f'bs_node_name: {bs_node_name}')
    if pm.objExists(bs_node_name):
        LOGGER.warning(f'Name {bs_node_name} already exists')
        bs_node = pm.PyNode(bs_node_name)
        pm.blendShape(bs_node, e=True, t=(base_geo, 1, target_geo, 1.0))
        LOGGER.info(f'bs_node: {bs_node}')
    else:
        pm.select(clear=True)
        LOGGER.debug(f'target_geo: {target_geo}')
        LOGGER.debug(f'base_geo: {base_geo}')
        LOGGER.debug(f'pm.blendShape({target_geo}, {base_geo}, '
                     f'frontOfChain={front_of_chain}, '
                     f'topologyCheck={topology_check}, name={bs_node_name})')
        bs_node = pm.blendShape(target_geo, base_geo,
                                frontOfChain=front_of_chain,
                                topologyCheck=topology_check,
                                name=bs_node_name)[0]
        LOGGER.info(f'bs_node: {bs_node}')

    if blendshape_weight:
        set_blendshape_weight(bs_node, blendshape_weight)

    return bs_node
