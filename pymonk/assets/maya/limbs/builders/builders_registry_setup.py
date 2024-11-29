from smks_core.pymonk.assets.maya.limbs.builders.builders_registry import (BuildersRegistry)
from smks_core.pymonk.assets.maya.limbs.builders.enums import Category
from smks_core.pymonk.assets.maya.limbs.builders.eye.config import (EYE_SUB_BUILDERS as
                                                  _EYE_SUB_BUILDERS)
from smks_core.pymonk.assets.maya.limbs.builders.guide_builders import (GUIDE_BUILDERS as
                                                      _GUIDE_BUILDERS)
from smks_core.pymonk.assets.maya.limbs.builders.mod_builders import MOD_BUILDERS as _MOD_BUILDERS
from smks_core.pymonk.assets.maya.limbs.builders.rig_builders import RIG_BUILDERS as _RIG_BUILDERS


BUILDERS_REGISTRY = BuildersRegistry()


for _builder in _GUIDE_BUILDERS:
    BUILDERS_REGISTRY.register_builder(_builder, Category.GUIDE)

for _builder in _MOD_BUILDERS:
    BUILDERS_REGISTRY.register_builder(_builder, Category.MOD)

for _builder in _RIG_BUILDERS:
    BUILDERS_REGISTRY.register_builder(_builder, Category.RIG)

for _builder in _EYE_SUB_BUILDERS:
    BUILDERS_REGISTRY.register_builder(_builder, Category.RIG)
