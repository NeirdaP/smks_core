from smks_core.rigging.pymonk.builders.rig_builders.base_ribbon_rig_builder \
    import BaseRibbonRigBuilder

from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_attributes import AttributesEnum

SYSTEM_NODES = AttributesEnum.SYSTEM_NODES


class RibbonRigBuilder(BaseRibbonRigBuilder):
    """
    Ribbon Rig builder that creates Ribbon from skin_joints.
    """

    def __init__(self, *args, **kwargs):
        super(RibbonRigBuilder, self).__init__(*args, **kwargs)

    def delete(self):
        pass
