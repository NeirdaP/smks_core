from pymel.core.nodetypes import Transform

from smks_core.logging import LOGGER
from smks_core.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.maya.nodes.create.dag import dag_node
from smks_core.maya.nodes.create.elements import RigElement
from smks_core.maya.nodes.xforms.constants import MAYA_IDENTITY, DEFAULT_SCALE
from smks_core.maya.rigging.constants import DEFAULT_TRANSFORM_TYPE


def create_locator(core_name='new_locator#',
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

    _rig_element = RigElement.LOCATOR
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=_rig_element, side=side,
                                      extra_part=extra_part)
    LOGGER.info(f'name: {name}')
    transform_type = transform_type if transform_type else (
        RigElement.transform_type(_rig_element))
    shape_type = RigElement.shape_type(_rig_element)
    return dag_node(name=name, parent=parent, shape_type=shape_type,
                    matrix=matrix, scale=scale, transform_type=transform_type)
