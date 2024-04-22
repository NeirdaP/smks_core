from .builders_manager import BuildersManager
from .guide_builders import GUIDE_BUILDERS
from .mod_builders import MOD_BUILDERS
from .rig_builders import RIG_BUILDERS
from .eye.config import EYE_SUB_BUILDERS


BUILDERS_MANAGER = BuildersManager()


for _builder in GUIDE_BUILDERS:
    BUILDERS_MANAGER.register_guide_builder(_builder)

for _builder in MOD_BUILDERS:
    BUILDERS_MANAGER.register_mod_builder(_builder)

for _builder in RIG_BUILDERS:
    BUILDERS_MANAGER.register_rig_builder(_builder)

for _builder in EYE_SUB_BUILDERS:
    BUILDERS_MANAGER.register_rig_builder(_builder)
