from smks_core.pymonk.assets.maya.limbs.builders.rig_builders._base_eye_part_rig_builder import (
    _BaseEyePartRigBuilder)


class EyeSpecularRigBuilder(_BaseEyePartRigBuilder):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def _create_part_anim(self):
        pass
