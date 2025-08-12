from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.nodes.create import dag_node, create_axes_locator_shape
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.maya.nodes.xforms.constants import (MAYA_IDENTITY,
                                                       DEFAULT_SCALE)
from smks_core.src.maya.nodes.xforms.enums import MayaXform
from smks_core.src.maya.rigging.constants import DEFAULT_TRANSFORM_TYPE


def create_axes_locator(core_name='new_tri_locator#', matrix=MAYA_IDENTITY,
                        naming_convention=DEFAULT_NAMING_CONVENTION,
                        parent=None, scale=DEFAULT_SCALE, side=None,
                        transform_type: MayaXform=DEFAULT_TRANSFORM_TYPE):
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=MayaDgType.LOCATOR,
                                      side=side)
    _transform = dag_node(name=name, matrix=matrix, parent=parent, scale=scale,
                          transform_type=transform_type)
    create_axes_locator_shape(_transform)
    return _transform
