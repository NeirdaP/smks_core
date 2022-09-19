from smks_core.rigging.pymonk.limbs._abstract_limbs import CenterLimb


class Root(CenterLimb):
    def __init__(self):
        super(Root, self).__init__()
        self._graph_offset = (0, 0)
        self.color = 'green'

    @property
    def graph_offset(self):
        """
        Root graph offset os protected and read-only
        :return: default x, y position of a root 2d graph node
        :rtype: tuple of two zeros (0, 0)
        """
        return self._graph_offset
