from smks_core.rigging.pymonk.builders.rig_builders.ik_spline_rig_builder \
    import IkSplineRigBuilder


class LegIkSplineRigBuilder(IkSplineRigBuilder):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.limb_labels = ('hip', 'knee', 'ankle')
