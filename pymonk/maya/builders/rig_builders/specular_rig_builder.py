from smks_core.pymonk.maya.builders.eye.eye_part_mixin import SpecularMixin
from smks_core.pymonk.maya.builders.rig_builders._eye_part_rig_builder\
    import _EyePartRigBuilder


class SpecularRigBuilder(SpecularMixin, _EyePartRigBuilder):
    def _create_part_anim(self):
        pass
