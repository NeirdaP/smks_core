from smks_core.maya.rigging.pymonk.builders.rig_builders.auto_aim_ik_chain_post_rig_builder import AutoAimIkChainPostRigBuilder

from smks_core.maya.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class FootHipAimIkPostRigBuilder(AutoAimIkChainPostRigBuilder):
    """
    Post Rig Builder that creates a constraint from Foot Ik Anim controller
    onto first Hip Ik Joint. Helps to have more cartoony deformations around
    the hip area depending on the leg's pose.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @property
    def aim_ancestor_type(self):
        """
        Returns (str): limb type to be searched in the parents to get the
        auto aim limb.
        """
        return PymonkEnum.HIP

    @property
    def aim_ancestor_target_type(self):
        return PymonkEnum.LEG

    def build(self):
        super().build()
