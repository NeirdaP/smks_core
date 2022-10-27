from smks_core.naming_conventions import get_convention


DEFAULT_SIDE_COLOR = 'blue'


class AssetNameError(Exception):
    def __init__(self, message):
        super(AssetNameError, self).__init__(message)


class AbstractLimb(object):
    """
    Class that defines the simplest possible Limb interface for the Pymonk
    Controller, or User to interact with
    """

    def __init__(self):
        super(AbstractLimb, self).__init__()
        self.color = 'yellow'

        # Stores the data (usefull nodes, limb settings)
        self._limb_loc = None

    @property
    def limb_loc(self):
        return self._limb_loc

    @property
    def graph_offset(self):
        """
        Root graph offset os protected and read-only
        :return: default x, y position of a root 2d graph node
        :rtype: tuple of two zeros (0, 0)
        """
        return self._graph_offset

    @graph_offset.setter
    def graph_offset(self, value):
        if not isinstance(value, (list, tuple)):
            raise TypeError('Expected a value of type (list, tuple), '
                            'got: {}'.format(type(value)))
        if len(value) != 2:
            raise IndexError('Expected an X, Y value, got {}'.format(len(
                value)))
        self._graph_offset = value

    @property
    def side(self):
        return self.limb_loc.get_side_name()

    @side.setter
    def side(self, side_name):
        self.limb_loc.set_side(side_name)

    @property
    def naming_convention(self):
        """
        Return a naming convention instance based on the current
        value set in
        self.naming_convention_name
        :return: naming convention instance
        :rtype: NamingConvention
        """
        print('self.limb_loc.naming_convention_name: {}'.format(
            self.limb_loc.naming_convention_name))
        return get_convention(self.limb_loc.naming_convention_name.get())

    def set_limb_loc(self, limb_loc, asset_name=None):
        if asset_name is not None:
            raise AssetNameError(
                'Only Root Limbs should be given an asset_name. Expected '
                'None, got {}.'.format(asset_name))
        self._limb_loc = limb_loc
        limb_loc.graph_offset.set(self.graph_offset)
        limb_loc.color.set(self.color)
        limb_loc.set_maya_joint_type_label(self.name)

    def set_limb_from_limb_loc(self, limb_loc):
        # self.side = limb_loc.
        limb_loc.set_side(self.side)
        self.color = limb_loc.color.get()
        self._graph_offset = limb_loc.graph_offset.get()

    @property
    def name(self):
        return self.__class__.__name__.lower()

    def create_limb_guides(self, rebuild=False):
        """
        Create given limb's guides
        :param rebuild: rebuild state (True/False)
        :type rebuild: boolean
        """
        # Create an instance of GuideBuilder
        guide_builder = GuideBuilder(self.limb_loc)

        # Ask the guide_builder to create the guides
        guide_builder.create(rebuild=rebuild)


class CenterLimb(AbstractLimb):
    def __init__(self):
        super(CenterLimb, self).__init__()
        # self.side = 'Center'
        self.color = 'yellow'

    @property
    def side(self):
        return self.limb_loc.get_side_name() if self.limb_loc else 'Center'


class SideLimb(AbstractLimb):
    def __init__(self):
        super(SideLimb, self).__init__()
        # self.side = 'Left'
        self.color = DEFAULT_SIDE_COLOR

    @property
    def side(self):
        return self.limb_loc.get_side_name() if self.limb_loc else 'Left'
