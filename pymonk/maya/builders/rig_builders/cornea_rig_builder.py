from smks_core.pymonk.maya.builders.eye.eye_part_mixin import CorneaMixin
from smks_core.pymonk.maya.builders.rig_builders._eye_part_rig_builder import (
    _EyePartRigBuilder)


class CorneaRigBuilder(CorneaMixin, _EyePartRigBuilder):
    def build(self):
        """old deprecated _create_part_anim method"""
        pass
