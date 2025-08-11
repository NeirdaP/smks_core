# Core - Maya
from smks_core.src.maya.naming_conventions.enums import (
    NamingConventionInstance, NamingConventionName)
from smks_core.src.maya.naming_conventions.karlab import Karlab
from smks_core.src.maya.naming_conventions.maya_naming_convention import (
    MayaNamingConvention)
from smks_core.src.maya.naming_conventions.rabbids import Rabbids
from smks_core.src.maya.naming_conventions.supamonks import Supamonks
from smks_core.src.maya.nodes.rigging.enums import RigDagType


GLM_SUFFIX = 'glm'
LENGTH_PUPPET_NAMESPACE = 'length_puppet'
LENGTH_PUPPET_REF_NODE = f'{LENGTH_PUPPET_NAMESPACE}RN'

# Singletons
SUPAMONKS_NAMING_CONVENTION = Supamonks()
RABBIDS_NAMING_CONVENTION = Rabbids()
KARLAB_NAMING_CONVENTION = Karlab()

DEFAULT_NAMING_CONVENTION: MayaNamingConvention = (
    NamingConventionInstance.SUPAMONKS.value)
DEFAULT_WHEEL_BLEND_ATTR_NAME = DEFAULT_NAMING_CONVENTION.get_attr_name('roll')
DEFAULT_NAMING_CONVENTION_NAME: str = DEFAULT_NAMING_CONVENTION.name
DEFAULT_SKIN_PROXY_SUFFIX = DEFAULT_NAMING_CONVENTION.types.get(
    RigDagType.SKIN_PROXY)
DEFAULT_RIVET_SUFFIX = DEFAULT_NAMING_CONVENTION.types.get(RigDagType.RIVET)


NAMING_CONVENTION_NAMES = [_ for _ in NamingConventionName]
