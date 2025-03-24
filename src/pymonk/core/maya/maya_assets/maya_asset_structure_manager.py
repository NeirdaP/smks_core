from smks_core.src.pymonk.core.enums.pymonk_enum import PymonkEnum

from smks_core.src.pymonk.core.maya.maya_limbs.maya_root_limb import MayaRootLimb


class MayaAssetStructureManager(object):
    _CHILDREN_KEY = PymonkEnum.CHILDREN_KEY

    def __init__(self, root: MayaRootLimb):
        super().__init__()
        self._root = root

    @property
    def root(self):
        return self._root
