# Core - Maya
from smks_core.src.maya.core.nodes.rigging_enums import RigDagType

# Local Relative Imports
from .maya_naming_convention import MayaNamingConvention
from .enums import NamingConventionInstance, NamingConventionName
from smks_core.src.maya.core.nodes.dg import MayaDgType

GLM_SUFFIX = 'glm'
LENGTH_PUPPET_NAMESPACE = 'length_puppet'
LENGTH_PUPPET_REF_NODE = f'{LENGTH_PUPPET_NAMESPACE}RN'

DEFAULT_NAMING_CONVENTION: MayaNamingConvention = (
    NamingConventionInstance.SUPAMONKS.value)
DEFAULT_WHEEL_BLEND_ATTR_NAME = DEFAULT_NAMING_CONVENTION.get_attr_name('roll')
DEFAULT_NAMING_CONVENTION_NAME: str = DEFAULT_NAMING_CONVENTION.name
DEFAULT_SKIN_PROXY_SUFFIX = DEFAULT_NAMING_CONVENTION.types.get(
    RigDagType.SKIN_PROXY)
DEFAULT_RIVET_SUFFIX = DEFAULT_NAMING_CONVENTION.types.get(RigDagType.RIVET)

NAMING_CONVENTION_NAMES = [_ for _ in NamingConventionName]

CONVENTION_NAME_TO_INSTANCE = {
    name.lower(): member.value
    for name, member in NamingConventionInstance.__members__.items()
}
ANIMATION_CONTROLLERS_SET = DEFAULT_NAMING_CONVENTION.compute_name(
        'all_anim', MayaDgType.OBJECT_SET)
ADDITIONAL_SET_NAME = DEFAULT_NAMING_CONVENTION.compute_name(
        'additional_anim', MayaDgType.OBJECT_SET)
