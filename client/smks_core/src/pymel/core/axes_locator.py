# Core - Maya
from smks_core.src.maya.naming_conventions import DEFAULT_NAMING_CONVENTION

# Core - Maya - Nodes
from smks_core.src.maya.core.nodes.dg import MayaDgType
from smks_core.src.maya.core.nodes.xforms.constants import (MAYA_IDENTITY,
                                                            DEFAULT_SCALE)
from smks_core.src.maya.core.nodes.xforms.enums import MayaXform

# Core - Maya -Rigging
from smks_core.src.maya.rigging.constants import DEFAULT_TRANSFORM_TYPE

# Local Relative Imports
from .nodes.dag.create import create_axes_locator_shape
from .nodes.dag.dag_node_utils import dag_node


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
