from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.nodes.create import dag_node
from smks_core.src.maya.nodes.rigging.enums import RigDagType

from smks_core.src.maya.nodes.xforms.constants import (MAYA_IDENTITY,
                                                       DEFAULT_SCALE)


def create_pole_vector(core_name='new_pole_vector#',
                       rig_dag_type: RigDagType=RigDagType.POLE_VECTOR,
                       matrix=MAYA_IDENTITY,
                       naming_convention=DEFAULT_NAMING_CONVENTION,
                       parent=None,
                       extra_part=None,
                       scale=DEFAULT_SCALE,
                       side=None,
                       transform_type=None):
    """
    Return a new locator item
    """
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=rig_dag_type, side=side,
                                      extra_part=extra_part)
    return dag_node(name=name, rig_dag_type=rig_dag_type,
                    parent=parent,
                    matrix=matrix, scale=scale,
                    transform_type=transform_type)
