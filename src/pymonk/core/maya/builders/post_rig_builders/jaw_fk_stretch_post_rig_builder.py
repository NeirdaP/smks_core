from smks_core.src.pymonk.core.maya.builders.post_rig_builders.\
    fk_stretch_post_rig_builder import FkStretchPostRigBuilder


class JawFkStretchPostRigBuilder(FkStretchPostRigBuilder):

    def build(self):
        super().build()
