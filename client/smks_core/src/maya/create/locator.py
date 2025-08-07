from pymel.core.nodetypes import Transform

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.nodes.create import dag_node
from smks_core.src.maya.nodes.rigging.enums import RigDagType
from smks_core.src.maya.nodes.xforms.constants import MAYA_IDENTITY, DEFAULT_SCALE
from smks_core.src.maya.rigging.constants import DEFAULT_TRANSFORM_TYPE


def create_locator(core_name='new_locator#',
                   rig_dag_type: RigDagType=RigDagType.LOCATOR,
                   matrix=MAYA_IDENTITY,
                   naming_convention=DEFAULT_NAMING_CONVENTION,
                   parent=None,
                   extra_part: str=None,
                   scale=DEFAULT_SCALE,
                   side=None,
                   transform_type=DEFAULT_TRANSFORM_TYPE) -> Transform:
    """
    Return a new locator item
    """
    LOGGER.info(f'core_name: {core_name}')
    LOGGER.info(f'parent: {parent}')
    LOGGER.info(f'matrix: {matrix}')
    LOGGER.info(f'extra_part: {extra_part}')

    name = naming_convention.get_name(core_name=core_name,
                                      item_type=rig_dag_type, side=side,
                                      extra_part=extra_part)
    LOGGER.info(f'name: {name}')
    transform = dag_node(name=name, rig_dag_type=rig_dag_type, parent=parent,
                         matrix=matrix, scale=scale,
                         transform_type=transform_type)
    assert isinstance(transform, Transform)
    return transform
