
DEFAULT_SIDE_COLOR = 'blue'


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

    def set_limb_loc(self, limb_loc):
        self._limb_loc = limb_loc

    @property
    def name(self):
        return self.__class__.__name__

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
        self.side = 'Center'
        self.color = 'yellow'


class SideLimb(AbstractLimb):
    def __init__(self):
        super(SideLimb, self).__init__()
        self.side = 'Left'
        self.color = DEFAULT_SIDE_COLOR
