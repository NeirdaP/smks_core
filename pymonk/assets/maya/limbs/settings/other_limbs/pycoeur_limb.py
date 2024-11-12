from smks_core.pymonk.assets.maya.limbs.settings.other_limbs.custom_limb\
    import Custom


class Pycoeur(Custom):
    """
    Limb that is defined to be a holder for additional animation controllers in
    the Pycoeur.
    """
    def __init__(self, custom_limb_type):
        super().__init__(custom_limb_type)

        # self._conditional_guide_builders = [(True, 'GuideBuilder'), ]
        self._conditional_guide_builders = []
        self._conditional_mod_builders = []
        # self._conditional_rig_builders = [
        #     (True, 'PreRigBuilder'),
        #     (AttributesEnum.ADD_FK, 'FkRigBuilder'),
        #     (AttributesEnum.IS_FK_CHAIN, 'FkChainRigBuilder'),
        #     (AttributesEnum.ADD_IK, 'IkRigBuilder'),
        #     (True, 'SkinRigBuilder'),
        #     (AttributesEnum.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
        #     (AttributesEnum.FK_PARENT_SWITCH, 'FkParentSwitchRigBuilder'),
        #     (AttributesEnum.IK_PARENT_SWITCH, 'IkParentSwitchRigBuilder'),
        #     (AttributesEnum.ADD_RIBBON, 'RibbonRigBuilder'),
        #     (True, 'PostRigBuilder'),
        # ]
        self._conditional_rig_builders = []
