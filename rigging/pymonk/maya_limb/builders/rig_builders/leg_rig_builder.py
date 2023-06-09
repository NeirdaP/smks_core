from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.ik_rig_builder \
    import IkRigBuilder


class LegRigBuilder(IkRigBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(LegRigBuilder, self).__init__(pymel_limb, limb_settings)

    def build(self):
        super(LegRigBuilder, self).build()
        self.ik_attr.set(1)
        # self.switch_anim.ik.set(lock=False)
        # self.switch_anim.ik.set(True, lock=True)
