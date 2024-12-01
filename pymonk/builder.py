from smks_core.pymonk.limbs.limb import Limb


class Builder(object):
    def __init__(self, limb: Limb):
        super().__init__()
        self._limb = limb

    @property
    def limb(self):
        return self._limb
