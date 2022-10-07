from smks_core.rigging.pymonk.limbs._abstract_limbs import CenterLimb
from smks_core.logging import LOGGER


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

    def set_limb_loc(self, limb_loc, character_name):
        super(Root, self).set_limb_loc(limb_loc)
        if not character_name:
            raise NameError('LimbLoc of type root requires a '
                            'character_name')
        limb_loc.set_character_name(character_name)

    def create_character_guides(self, limb_loc, rebuild=False):
        """
        Create entire character's guides
        :param limb_loc: root loc instance
        :type limb_loc: LimbLoc
        :param rebuild: rebuild state (True/False)
        :type rebuild: boolean
        """
        self.create_limb_guides(limb_loc, rebuild=rebuild)
        children = limb_loc.get_children()
        if children:
            for child in children:
                LOGGER.info('Building {} guides...'.format(child))
                self.create_character_guides(child, rebuild=rebuild)

    def set_preset(self):
        """
        Apply a preset (biped, quadruped, etc...) to character through its root
        """
        self.add_child_limb(self.limb_loc)
