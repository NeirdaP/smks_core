from smks_core.maya.naming_conventions.enums import RiggingNodeType, SupaSide
from smks_core.maya.naming_conventions.karlab import Karlab
from smks_core.maya.naming_conventions.rabbids import Rabbids
from smks_core.maya.naming_conventions.supamonks import Supamonks


GLM_SUFFIX = 'glm'
LENGTH_PUPPET_NAMESPACE = 'length_puppet'
LENGTH_PUPPET_REF_NODE = f'{LENGTH_PUPPET_NAMESPACE}RN'

# Singletons
SUPAMONKS_NAMING_CONVENTION = Supamonks()
RABBIDS_NAMING_CONVENTION = Rabbids()
KARLAB_NAMING_CONVENTION = Karlab()

DEFAULT_NAMING_CONVENTION = SUPAMONKS_NAMING_CONVENTION
DEFAULT_WHEEL_BLEND_ATTR_NAME = DEFAULT_NAMING_CONVENTION.get_attr_name('roll')
DEFAULT_NAMING_CONVENTION_NAME = DEFAULT_NAMING_CONVENTION.name
DEFAULT_SKIN_PROXY_SUFFIX = DEFAULT_NAMING_CONVENTION.types.get(
    RiggingNodeType.SKIN_PROXY)

# Sides
MIRROR_SIDES = SupaSide.LEFT, SupaSide.RIGHT
EXTENDED_SIDES = list(MIRROR_SIDES) + [SupaSide.CENTER, ]
