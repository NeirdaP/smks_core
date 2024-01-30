from smks_core.rigging.pymonk.builders.rig_builders.ik_spline_rig_builder import \
    IkSplineRigBuilder


class ArmIkSplineRigBuilder(IkSplineRigBuilder):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.limb_labels = ('shoulder', 'elbow', 'wrist')
