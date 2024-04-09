from smks_core.maya.rigging.pymonk.builders.rig_builders._base_ik_spline_rig_builder import \
    _BaseIkSplineRigBuilder


class ArmIkSplineRigBuilder(_BaseIkSplineRigBuilder):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.limb_labels = ('shoulder', 'elbow', 'wrist')
