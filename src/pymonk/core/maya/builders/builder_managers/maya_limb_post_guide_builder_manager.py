from smks_core.src.pymonk.core.limbs.limb_builder_manager import (
    LimbBuilderManager)
from smks_core.src.pymonk.core.maya.builders.builders_registry_setup import (
    get_post_guide_builders)
from smks_core.src.pymonk.core.maya.builders.enums import Category


class MayaLimbPostGuideBuilderManager(LimbBuilderManager):
    category = Category.POST_GUIDE
    function = get_post_guide_builders
