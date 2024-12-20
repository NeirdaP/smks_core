from smks_core.pymonk.limbs.limb_builder_manager import (
    LimbBuilderManager)
from smks_core.pymonk.maya.builders.builders_registry_setup import (
    get_mod_builders)
from smks_core.pymonk.maya.builders.enums import Category


class MayaLimbModBuilderManager(LimbBuilderManager):
    category = Category.MOD
    function = get_mod_builders
