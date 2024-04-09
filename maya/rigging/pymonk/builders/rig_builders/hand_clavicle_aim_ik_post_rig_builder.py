from smks_core.maya.rigging.pymonk.builders.rig_builders.auto_aim_ik_chain_post_rig_builder import AutoAimIkChainPostRigBuilder

from smks_core.maya.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class HandClavicleAimIkPostRigBuilder(AutoAimIkChainPostRigBuilder):
    """
    Post Rig Builder that creates a constraint from Hand Ik Anim controller
    onto first Clavicle Ik Joint. Helps to have more cartoony deformations
    around the clavicle area depending on the arm's pose.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @property
    def aim_ancestor_type(self):
        """
        Returns (str): limb type to be searched in the parents to get the
        auto aim limb.
        """
        return PymonkEnum.CLAVICLE

    @property
    def aim_ancestor_target_type(self):
        return PymonkEnum.ARM

    def build(self):
        super().build()
