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
        # Stores the data (usefull nodes, limb settings)
        self._pymel_limb = None
        self._color = 'yellow'
        self._graph_offset = [0, 0]

    @property
    def pymel_limb(self):
        return self._pymel_limb

    @property
    def color(self):
        if self.pymel_limb:
            return self.pymel_limb.color
        return self._color

    @color.setter
    def color(self, color):
        self.pymel_limb.color.set(color)

    @property
    def label(self):
        return '{}{}'.format(
            self.pymel_limb.nodeName(), self.pymel_limb.increment.get())

    @property
    def graph_offset(self):
        """
        Root graph offset os protected and read-only
        :return: default x, y position of a root 2d graph node
        :rtype: tuple of two zeros (0, 0)
        """
        if self.pymel_limb:
            return self.pymel_limb.graph_offset.get()
        else:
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
        return self.pymel_limb.get_side_name()

    @side.setter
    def side(self, side_name):
        self.pymel_limb.set_side(side_name)

    @property
    def naming_convention_name(self):
        """
        Return a naming convention name based on the current
        value set in self.pymel_limb.naming_convention_name
        :return: naming convention name
        :rtype: str
        """
        return self.pymel_limb.naming_convention_name.get()

    @property
    def naming_convention(self):
        """
        Return a naming convention instance based on the current
        value set in self.naming_convention_name
        :return: naming convention instance
        :rtype: NamingConvention
        """
        return get_convention(self.naming_convention_name)

    def set_pymel_limb(self, pymel_limb, asset_name=None):
        if asset_name is not None:
            raise AssetNameError(
                'Only Root Limbs should be given an asset_name. Expected '
                'None, got {}.'.format(asset_name))
        self._pymel_limb = pymel_limb
        pymel_limb.graph_offset.set(self.graph_offset)
        pymel_limb.color.set(self.color)
        pymel_limb.set_maya_joint_type_label(self.name)

    def set_limb_from_pymel_limb(self, pymel_limb):
        # self.side = limb_loc.
        pymel_limb.set_side(self.side)
        self._color = pymel_limb.color.get()
        self._graph_offset = pymel_limb.graph_offset.get()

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
        guide_builder = GuideBuilder(self.pymel_limb)

        # Ask the guide_builder to create the guides
        guide_builder.create(rebuild=rebuild)


class CenterLimb(AbstractLimb):
    def __init__(self):
        super(CenterLimb, self).__init__()
        # self.side = 'Center'
        self._color = 'yellow'

    @property
    def side(self):
        return self.pymel_limb.get_side_name() if self.pymel_limb else 'Center'


class SideLimb(AbstractLimb):
    def __init__(self):
        super(SideLimb, self).__init__()
        # self.side = 'Left'
        self._color = DEFAULT_SIDE_COLOR

    @property
    def side(self):
        return self.pymel_limb.get_side_name() if self.pymel_limb else 'Left'
