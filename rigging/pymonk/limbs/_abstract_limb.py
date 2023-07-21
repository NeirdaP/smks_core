from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class _AbstractLimb(object):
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

    def __init__(self):
        super(_AbstractLimb, self).__init__()
