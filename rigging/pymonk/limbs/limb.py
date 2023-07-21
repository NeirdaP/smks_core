from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb import MayaLimb


class Limb(MayaLimb):
    """
    Class that controls a Limb (considered a model)
    """

    def __init__(self, pymel_limb):
        super(Limb, self).__init__(pymel_limb)
