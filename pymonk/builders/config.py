from smks_core.pymonk.builders.manager import BuildersManager
from smks_core.pymonk.builders.eye.config import (EYE_SUB_BUILDERS as
                                                  _EYE_SUB_BUILDERS)
from smks_core.pymonk.builders.guide_builders import (GUIDE_BUILDERS as
                                                      _GUIDE_BUILDERS)
from smks_core.pymonk.builders.mod_builders import MOD_BUILDERS as _MOD_BUILDERS
from smks_core.pymonk.builders.rig_builders import RIG_BUILDERS as _RIG_BUILDERS


BUILDERS_MANAGER = BuildersManager()


for _builder in _GUIDE_BUILDERS:
    BUILDERS_MANAGER.register_guide_builder(_builder)

for _builder in _MOD_BUILDERS:
    BUILDERS_MANAGER.register_mod_builder(_builder)

for _builder in _RIG_BUILDERS:
    BUILDERS_MANAGER.register_rig_builder(_builder)

for _builder in _EYE_SUB_BUILDERS:
    BUILDERS_MANAGER.register_rig_builder(_builder)
