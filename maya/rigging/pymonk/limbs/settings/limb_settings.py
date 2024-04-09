from smks_core.maya.rigging.pymonk.limbs.settings._abstract_limb_settings import (
    _AbstractLimbSettings)
from smks_core.maya.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum)


class LimbSettings(_AbstractLimbSettings):
    """
    Provide default settings for every limb type.
    """

    def get_initializer(self):
        from smks_core.maya.rigging.pymonk.builders.limb_initializers.limb_initializer import LimbInitializer
        return LimbInitializer

    def __init__(self):
        super().__init__()
        self._conditional_guide_builders = [(True, 'GuideBuilder'), ]
        self._conditional_mod_builders = []
        self._conditional_rig_builders = [
            (True, 'PreRigBuilder'),
            (AttributesEnum.ADD_FK, 'FkRigBuilder'),
            (AttributesEnum.IS_FK_CHAIN, 'FkChainRigBuilder'),
            (AttributesEnum.ADD_IK, 'IkRigBuilder'),
            (True, 'SkinRigBuilder'),
            (AttributesEnum.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            (AttributesEnum.FK_PARENT_SWITCH, 'FkParentSwitchRigBuilder'),
            (AttributesEnum.IK_PARENT_SWITCH, 'IkParentSwitchRigBuilder'),
            (AttributesEnum.ADD_RIBBON, 'RibbonRigBuilder'),
            (True, 'PostRigBuilder'),
        ]
        self._conditional_post_rig_builders = []

    @property
    def conditional_guide_builders(self) -> list:
        return self._conditional_guide_builders

    @property
    def conditional_mod_builders(self) -> list:
        return self._conditional_mod_builders

    @property
    def conditional_rig_builders(self) -> list:
        return self._conditional_rig_builders

    @property
    def conditional_post_rig_builders(self) -> list:
        return self._conditional_post_rig_builders
