from smks_core.src.maths.vectors.data_formats import Vector3
from smks_core.src.maya.create.guide import _create_guide_transform
from smks_core.src.maya.naming_conventions.maya_naming_convention import (
    MayaNamingConvention)

from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import (
    ShapePreset)
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.nodes.rigging.enums import RigDagType
from smks_core.src.maya.nodes.xforms.constants import (MAYA_IDENTITY,
                                                       DEFAULT_SCALE)
from smks_core.src.maya.rigging.constants import DEFAULT_AIM_AXIS


def create_eye_guide(
        core_name='new_guide_node#',
        rig_dag_type: RigDagType = RigDagType.EYE_GUIDE,
        matrix: list[float] = MAYA_IDENTITY,
        naming_convention: MayaNamingConvention = DEFAULT_NAMING_CONVENTION,
        parent=None,
        side=None,
        extra_part: str = None,
        scale: tuple[float, float, float] = DEFAULT_SCALE,
        shape_direction: Vector3 = DEFAULT_AIM_AXIS):
    """
    Args:
        core_name:
        rig_dag_type:
        matrix: Defaults to MAYA_IDENTITY.
        naming_convention:  Defaults to DEFAULT_NAMING_CONVENTION.
        parent:
        side:
        extra_part: Defaults to ''.
        scale: Defaults to DEFAULT_SCALE.
        shape_direction: Defaults to DEFAULT_AIM_AXIS.

    Returns:
        New guide transform
    """
    return _create_guide_transform(core_name=core_name,
                                   rig_dag_type=rig_dag_type,
                                   matrix=matrix,
                                   naming_convention=naming_convention,
                                   parent=parent, side=side,
                                   extra_part=extra_part,
                                   scale=scale,
                                   shape_preset=ShapePreset.CUBE,
                                   shape_direction=shape_direction)
