from smks_core.pymonk.maya.builders.eye.eye_part_mixin import EyeballMixin
from smks_core.pymonk.maya.builders.rig_builders._eye_part_rig_builder import (
    _EyePartRigBuilder)


class EyeballRigBuilder(EyeballMixin, _EyePartRigBuilder):
    def _create_part_anim(self):
        pass
