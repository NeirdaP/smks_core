from smks_core.rigging.pymonk.builders.rig_builders.base_ik_spline_rig_builder \
    import BaseIkSplineRigBuilder


class IkSplineRigBuilder(BaseIkSplineRigBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(IkSplineRigBuilder, self).__init__(pymel_limb, limb_settings)
