from smks_core.pymonk.assets.maya.limbs.settings._abstract_limb_settings\
    import _AbstractLimbSettings
from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import AttributeRegistry


class LimbSettings(_AbstractLimbSettings):
    """
    Provide default settings for every limb type.
    """

    def get_initializer(self):
        from smks_core.pymonk.assets.maya.builders.limb_initializers.\
            limb_initializer import LimbInitializer
        return LimbInitializer

    def __init__(self):
        super().__init__()
        self._conditional_guide_builders = [(True, 'GuideBuilder'), ]
        self._conditional_mod_builders = []
        self._conditional_rig_builders = [
            (True, 'PreRigBuilder'),
            (AttributeRegistry.ADD_FK, 'FkRigBuilder'),
            (AttributeRegistry.IS_FK_CHAIN, 'FkChainRigBuilder'),
            (AttributeRegistry.ADD_IK, 'IkRigBuilder'),
            (True, 'SkinRigBuilder'),
            (AttributeRegistry.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            (AttributeRegistry.FK_PARENT_SWITCH, 'FkParentSwitchRigBuilder'),
            (AttributeRegistry.IK_PARENT_SWITCH, 'IkParentSwitchRigBuilder'),
            (AttributeRegistry.ADD_RIBBON, 'RibbonRigBuilder'),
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
