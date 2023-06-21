from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.ik_rig_builder \
    import IkRigBuilder


class LegIkRigBuilder(IkRigBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(LegIkRigBuilder, self).__init__(pymel_limb, limb_settings)

    def build(self):
        super(LegIkRigBuilder, self).build()
        self.ik_attr.set(1)
        # self.switch_anim.ik.set(lock=False)
        # self.switch_anim.ik.set(True, lock=True)
