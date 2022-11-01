from smks_core.rigging.pymonk.limbs.base_limb import CenterLimb


class Spine(CenterLimb):
    def __init__(self):
        super(Spine, self).__init__()
        self.graph_offset = [0, -80]
        print('self.color: {}'.format(self.color))
