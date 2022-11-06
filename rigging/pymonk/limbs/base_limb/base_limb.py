from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME
from smks_core.naming_conventions import get_convention

from ...pymonk_enum import PymonkEnum
from .limb_exceptions import AssetNameError
from .limb_exceptions import MissingPymelLimbError


class BaseLimb(object):
    """
    Wrapper Class that defines the simplest possible Limb interface for the
    Pymonk
    Controller, or User to interact with
    """

    def __init__(self):
        super(BaseLimb, self).__init__()
        # Stores the data (useful nodes, limb settings)
        self._pymel_limb = None
        self._side = PymonkEnum.CENTER
        self._color = PymonkEnum.YELLOW
        self._graph_offset = [0, 0]
        self._graph_position = [0, 0]
        self._naming_convention_name = DEFAULT_NAMING_CONVENTION_NAME

    @property
    def name(self):
        """
        Return the class name, being the type of the limb
        :return: class name, being also the type of the limb represented
        :rtype: str
        """
        return self.__class__.__name__.lower()

    @property
    def pymel_limb(self):
        """
        Return the set pymel_limb if set, else None (default)
        :return: PymelLimb instance or None
        :rtype: PymelLimb
        """
        return self._pymel_limb

    @property
    def side(self):
        """
        Return the limb's side
        :return:
        :rtype:
        """
        if self.pymel_limb:
            return self.pymel_limb.get_side_name()
        return self._side

    @side.setter
    def side(self, side_name):
        """
        Set the stored pymel_limb's enum side attribute from given side_name
        :param side_name: desired side name of the limb
        :type side_name: str
        :raise Error: if no pymel_limb has been set yet.
        """
        self.pymel_limb.set_side(side_name)

    @property
    def color(self):
        """
        Get the stored pymel_limb's color name
        :return:
        :rtype:
        """
        if self.pymel_limb:
            return self.pymel_limb.color.get()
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
    def graph_position(self):
        """
        Root graph position os protected and read-only
        :return: default x, y position of a root 2d graph node
        :rtype: tuple of two zeros (0, 0)
        """
        if self.pymel_limb:
            return self.pymel_limb.graph_position.get()
        else:
            return self._graph_position

    @property
    def naming_convention_name(self):
        """
        Return a naming convention name based on the current
        value set in self.pymel_limb.naming_convention_name
        :return: naming convention name
        :rtype: str
        """
        if self.pymel_limb:
            return self.pymel_limb.naming_convention_name.get()
        else:
            return self._naming_convention_name

    @property
    def naming_convention(self):
        """
        Return a naming convention instance based on the current
        value set in self.naming_convention_name
        :return: naming convention instance
        :rtype: NamingConvention
        """
        return get_convention(self.naming_convention_name)

    @property
    def children(self):
        return self.pymel_limb.children

    @property
    def segments(self):
        return self.pymel_limb.segments.get()

    def set_pymel_limb(self, pymel_limb):
        self._pymel_limb = pymel_limb

    def initialize_pymel_limb(self, pymel_limb, asset_name=None):
        if not pymel_limb:
            raise MissingPymelLimbError('Please use set_pymel_limb method '
                                        'first')
        if asset_name is not None:
            raise AssetNameError(
                'Only Root Limbs should be given an asset_name. Expected '
                'None, got {}.'.format(asset_name))
        # pymel_limb.graph_offset.set(self._graph_offset)

        pymel_limb.initialize(
            limb_type=self.name,
            side=self._side.capitalize(),
            color=self._color,
            naming_convention_name=self.naming_convention_name
        )

    def set_limb_from_pymel_limb(self, pymel_limb):
        raise DeprecationWarning('Deprecated method.Please stop using it.')
        # self.side = limb_loc.
        # pymel_limb.set_side(self.side)
        # self._color = pymel_limb.color.get()
        # self._graph_offset = pymel_limb.graph_offset.get()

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