from ..base_limb.limb_exceptions import AssetNameError
from ..base_limb import CenterLimb
from smks_core.logging import LOGGER


class Root(CenterLimb):
    def __init__(self):
        super(Root, self).__init__()
        self._graph_offset = (0, 0)
        self._color = 'green'

    @property
    def graph_offset(self):
        """
        Root graph offset os protected and read-only
        :return: default x, y position of a root 2d graph node
        :rtype: tuple of two zeros (0, 0)
        """
        return self._graph_offset

    @property
    def asset_name(self):
        return self.pymel_limb.asset_name.get()

    def set_pymel_limb(self, pymel_limb):
        super(Root, self).set_pymel_limb(pymel_limb)

    def initialize_pymel_limb(self, pymel_limb, asset_name=None):
        super(Root, self).initialize_pymel_limb(pymel_limb, asset_name=None)
        if not asset_name:
            raise AssetNameError('Expected an asset_name, got {}'.format(
                asset_name))
        pymel_limb.set_asset_name(asset_name)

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
        self.add_child_limb(self.pymel_limb)
