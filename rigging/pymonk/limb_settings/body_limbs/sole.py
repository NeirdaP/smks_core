from smks_core.rigging.pymonk.limb_settings.base_limbs.base_side_limb import \
    BaseSideLimb
from smks_core.rigging.pymonk.maya_limb.builders.sole_rig_builder \
    import SoleRigBuilder


class Sole(BaseSideLimb):
    def __init__(self):
        super(Sole, self).__init__()
        self.graph_offset = [0, 40]
        self.offset = (0, 0, 0)
        self.segments = 3
        self.length = 7.14
        self.direction = (0, 0, -1)
        self.up_direction = (1, 0, 0)
        self.width = self.length * .66

    # def get_rig_builders(self, pymel_limb):
    #     """
    #
    #     :param pymel_limb:
    #     :type pymel_limb:
    #     :return:
    #     :rtype: tuple
    #     """
    #     return SoleRigBuilder(pymel_limb, self),
