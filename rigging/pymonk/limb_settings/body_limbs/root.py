from smks_core.rigging.pymonk.limb_settings.base_limb import CenterLimb
from smks_core.rigging.pymonk.maya_limb.builders.rig_builder.root_rig_builder\
    import RootRigBuilder


class Root(CenterLimb):
    def __init__(self):
        super(Root, self).__init__()
        self.graph_offset = (0, 0)
        self.offset = (0, 0, 0)
        self.color = 'green'
        self.length = 100

    def get_rig_builders(self, pymel_limb):
        """

        :param pymel_limb:
        :type pymel_limb:
        :return:
        :rtype: tuple
        """
        return RootRigBuilder(pymel_limb, self),
