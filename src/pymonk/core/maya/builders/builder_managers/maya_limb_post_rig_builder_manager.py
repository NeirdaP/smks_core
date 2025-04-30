from smks_core.src.pymonk.core.limbs.limb_builder_manager import (
    LimbBuilderManager)
from smks_core.src.pymonk.core.maya.builders.builders_registry_setup import (
    get_post_rig_builders)

from smks_core.src.pymonk.core.maya.builders.enums import Category


class MayaLimbPostRigBuilderManager(LimbBuilderManager):
    category = Category.POST_RIG
    function = get_post_rig_builders
