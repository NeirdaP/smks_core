from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.base_rig_builder \
    import BaseRigBuilder


class RigBuilder(BaseRigBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(RigBuilder, self).__init__(pymel_limb, limb_settings)

    def build(self):
        raise NotImplementedError('Not yet implemented.')

    def delete(self):
        raise NotImplementedError('Not yet implemented.')
