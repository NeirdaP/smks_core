from smks_core.maya.rigging.pymonk.builders.rig_builders._base_ribbon_rig_builder \
    import _BaseRibbonRigBuilder

from smks_core.maya.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum)

SYSTEM_NODES = AttributesEnum.SYSTEM_NODES


class RibbonRigBuilder(_BaseRibbonRigBuilder):
    """
    Ribbon Rig builder that creates Ribbon from skin_joints.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
