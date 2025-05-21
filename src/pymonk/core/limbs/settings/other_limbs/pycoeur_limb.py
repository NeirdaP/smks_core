from smks_core.src.pymonk.core.limbs.settings.other_limbs.custom_limb import (
    Custom)


class Pycoeur(Custom):
    """
    Limb that is defined to be a holder for additional animation controllers in
    the Pycoeur.
    Deprecated
    """
    def __init__(self, custom_limb_type):
        super().__init__(custom_limb_type)

    @property
    def conditional_guide_builders(self) -> list:
        return []

    @property
    def conditional_post_guide_builders(self) -> list:
        return []

    @property
    def conditional_mod_builders(self) -> list:
        return []

    @property
    def conditional_rig_builders(self) -> list:
        return []

    @property
    def conditional_post_rig_builders(self) -> list:
        return []
