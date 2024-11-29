from smks_core.pymonk.assets.maya.limbs.builders.rig_builders._base_ribbon_rig_builder import _BaseRibbonRigBuilder

from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import (
    AttributeRegistry)

SYSTEM_NODES = AttributeRegistry.SYSTEM_NODES


class RibbonRigBuilder(_BaseRibbonRigBuilder):
    """
    Ribbon Rig builder that creates Ribbon from skin_joints.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
