from smks_core.pymonk.builders.manager import BuildersManager
from smks_core.pymonk.builders.eye.config import EYE_SUB_BUILDERS
from smks_core.pymonk.builders.guide_builders import GUIDE_BUILDERS
from smks_core.pymonk.builders.mod_builders import MOD_BUILDERS
from smks_core.pymonk.builders.rig_builders import RIG_BUILDERS


BUILDERS_MANAGER = BuildersManager()


for _builder in GUIDE_BUILDERS:
    BUILDERS_MANAGER.register_guide_builder(_builder)

for _builder in MOD_BUILDERS:
    BUILDERS_MANAGER.register_mod_builder(_builder)

for _builder in RIG_BUILDERS:
    BUILDERS_MANAGER.register_rig_builder(_builder)

for _builder in EYE_SUB_BUILDERS:
    BUILDERS_MANAGER.register_rig_builder(_builder)
