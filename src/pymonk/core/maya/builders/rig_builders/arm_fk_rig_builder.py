from smks_core.src.pymonk.core.maya.builders.rig_builders.fk_rig_builder import \
    FkRigBuilder


class ArmFkRigBuilder(FkRigBuilder):
    def build(self):
        super().build()
        self.set_rotate_order('yxz')
