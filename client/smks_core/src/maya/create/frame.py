from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.nodes.create import dag_node
from smks_core.src.maya.nodes.rigging.enums import RigDagType
from smks_core.src.maya.nodes.xforms.constants import (MAYA_IDENTITY,
                                                       DEFAULT_SCALE)
from smks_core.src.maya.rigging.constants import (DEFAULT_AIM_AXIS,
                                                  DEFAULT_TRANSFORM_TYPE,
                                                  DEFAULT_FRAME)


def create_frame(
        core_name='new_controller#',
        rig_dag_type: RigDagType=RigDagType.FRAME,
        matrix=MAYA_IDENTITY,
        naming_convention=DEFAULT_NAMING_CONVENTION, parent=None, side=None,
        extra_part='', scale=DEFAULT_SCALE, shape_direction=DEFAULT_AIM_AXIS,
        shape_preset=DEFAULT_FRAME, transform_type=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new controller item
    """
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=rig_dag_type, side=side,
                                      extra_part=extra_part)
    return dag_node(name=name, rig_dag_type=rig_dag_type, parent=parent,
                    matrix=matrix, scale=scale,
                    shape_direction=shape_direction, shape_preset=shape_preset,
                    transform_type=transform_type)
