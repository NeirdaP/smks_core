from smks_core.rigging.pymonk.builders.rig_builders._base_rig_builder \
    import _BaseRigBuilder


class RigBuilder(_BaseRigBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(RigBuilder, self).__init__(pymel_limb, limb_settings)

    def build(self):
        raise NotImplementedError('Not yet implemented.')
