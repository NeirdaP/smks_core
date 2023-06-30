from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.limbs.limb_exceptions import PymelLimbTypeError
from smks_core.rigging.pymonk.limbs.pymel_limbs.pymel_limb import PymelLimb
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class MayaLimb(object):
    """
    Class that controls a Maya PymelLimb (considered a model)
    """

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
            return limb
        else:
            return cls.recursively_get_root_limb(limb.parent_limb)

    def __init__(self, pymel_limb):
        super(MayaLimb, self).__init__()
        self._pymel_limb = pymel_limb

    @property
    def pymel_limb(self):
        return self._pymel_limb

    @pymel_limb.setter
    def pymel_limb(self, item):
        if not isinstance(item, PymelLimb):
            raise PymelLimbTypeError(f'Expected a PymelLimb, got: {item} of '
                                     f'type {type(item)}.')

    @property
    def parent_limb(self):
        parent_node = self.pymel_limb.getParent()
        try:
            return MayaLimb(parent_node)
        except PymelLimbTypeError as e:
            LOGGER.warning(str(e))
            return None

    @property
    def type(self):
        return self.pymel_limb.otherType.get()

    @property
    def increment(self):
        return self.pymel_limb.increment.get()

    @property
    def label(self):
        core_name = self.pymel_limb.otherType.get()
        increment = self.increment
        increment = str(increment) if increment else ''
        return f'{core_name}{increment}'

    @property
    def root(self):
        """
        :return: root maya limbs
        :rtype: MayaLimb
        """
        return self.recursively_get_root_limb(self)
