from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.limbs.maya_limbs._abstract_maya_limb import \
    _AbstractMayaLimb
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_decorators import \
    unlock_pymel_limb
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class MayaLimbHierarchyManager(_AbstractMayaLimb):
    """
    Class that controls a Maya PymelLimb's hierarchy (considered a model)
    """
    def __init__(self, model=None, limb_settings=None):
        super(MayaLimbHierarchyManager, self).__init__(
            model=model, limb_settings=limb_settings)

    @classmethod
    def recursively_get_root_limb(cls, limb):
        """
        Recursively return the highest limbs of type root of the chain
        (Bottom-up method)
        :param limb:
        :type limb:
        :return:
        :rtype:
        """
        if limb.parent_limb is None and limb.type == PymonkEnum.ROOT:
            LOGGER.info(f'limb {limb} is the root!')
            return limb
        else:
            result = cls.recursively_get_root_limb(limb.parent_limb)
            LOGGER.info(f'Returning result: {result}')
            return result

    @unlock_pymel_limb
    def set_parent(self, *args, **kwargs):
        return self.pymel_limb.setParent(*args, **kwargs)
