from smks_core.src.pymonk.maya.builders.rig_builders._base_ik_spline_rig_builder\
    import _BaseIkSplineRigBuilder


class LegIkSplineRigBuilder(_BaseIkSplineRigBuilder):
    def __init__(self, limb):
        super().__init__(limb)
        self.limb_labels = ('hip', 'knee', 'ankle')
