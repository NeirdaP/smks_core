from smks_core.src.exceptions import NoShapeError
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.nodes.create import dag_node
from smks_core.src.maya.nodes.dag.shapes.constants import DEFAULT_LINE_WIDTH
from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import (
    ShapePreset)
from smks_core.src.maya.nodes.rigging.enums import RigDagType
from smks_core.src.maya.nodes.xforms.constants import (MAYA_IDENTITY,
                                                       DEFAULT_SCALE)
from smks_core.src.maya.rigging.constants import DEFAULT_AIM_AXIS


def create_guide_lock(core_name='new_guide_lock#',
                      rig_dag_type: RigDagType=RigDagType.GUIDE_LOCK,
                      transform_type=None,
                      matrix=MAYA_IDENTITY,
                      naming_convention=DEFAULT_NAMING_CONVENTION,
                      parent=None,
                      side=None,
                      extra_part=None,
                      scale=DEFAULT_SCALE,
                      shape_preset=ShapePreset.AXES,
                      shape_direction=DEFAULT_AIM_AXIS,
                      line_width=DEFAULT_LINE_WIDTH):
    """
    Return a new controller item
    """
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=rig_dag_type, side=side,
                                      extra_part=extra_part)
    new_controller = dag_node(name=name,
                              parent=parent,
                              matrix=matrix,
                              scale=scale,
                              transform_type=transform_type,
                              shape_type=MayaShapeType.NURBS_CURVE,
                              shape_preset=shape_preset,
                              shape_direction=shape_direction,
                              line_width=line_width)
    shapes = new_controller.getShapes()
    if not shapes:
        raise NoShapeError(f'Expected a guide_lock with shapes, got: {shapes}')
    return new_controller
