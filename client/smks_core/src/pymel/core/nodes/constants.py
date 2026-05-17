from smks_core.src.maya.core.nodes.dag.constants import TRANSFORM_TYPES
from smks_core.src.maya.core.nodes.dg.constants import SHADER_TYPES
from smks_core.src.maya.core.nodes.dg.deformers.config import DEFORMER_TYPES
from smks_core.src.maya.core.nodes.dg.deformers.constants import \
    BLENDSHAPE_TYPES
from smks_core.src.maya.core.nodes.dg.deformers.skin_clusters.constants import \
    SKIN_SOURCE_TYPES
from smks_core.src.pymel.core.nodes.dag.xforms import PM_TRANSFORM_TYPES
from smks_core.src.pymel.core.virtual_instances.utils import get_pm_types

PM_SKIN_SOURCE_TYPES = get_pm_types(SKIN_SOURCE_TYPES)
ALL_SKIN_SOURCE_TYPES = list(SKIN_SOURCE_TYPES) + list(PM_SKIN_SOURCE_TYPES)
ALL_TRANSFORM_TYPES = list(TRANSFORM_TYPES) + list(PM_TRANSFORM_TYPES)
PM_SHADER_TYPES = get_pm_types(SHADER_TYPES)
PM_BLENDSHAPE_TYPES = get_pm_types(BLENDSHAPE_TYPES)
PM_DEFORMER_TYPES = get_pm_types(DEFORMER_TYPES)
