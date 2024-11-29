from smks_core.pymonk.assets.maya.limbs.builders.rig_builders._base_ik_spline_rig_builder import \
    _BaseIkSplineRigBuilder


class LegIkSplineRigBuilder(_BaseIkSplineRigBuilder):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.limb_labels = ('hip', 'knee', 'ankle')
