from six import string_types

from smks_core.maya.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME
from smks_core.maya.naming_conventions import get_convention
from smks_core.maya.naming_conventions import get_convention_index

from smks_core.utils.python.properties import model_property


class NamingConventionController(object):
    """
    Generic controller with:
     - naming convention selection
     - side selection
    """
    def __init__(self, model):
        super().__init__()
        self._model = model

    # Properties
    @property
    def model(self):
        return self._model

    ui_naming_convention_name = model_property('ui_naming_convention_name',
                                               DEFAULT_NAMING_CONVENTION_NAME)
    ui_side = model_property('ui_side', None)

    def set_naming_convention_name(self, naming_convention_name):
        """
        Set a new naming_convention name, from which naming_convention (
        instance) and naming_convention_index (int) properties will
        automatically be updated
        :param naming_convention_name: Name of a registered naming convention
        :type naming_convention_name: str
        :raise TypeError: if given naming_convention_name is not in string_types
        :rtype:
        """
        if not isinstance(naming_convention_name, string_types):
            raise TypeError(f'Expected a naming_convention_name, got '
                            f'{type(naming_convention_name)}')
        self.ui_naming_convention_name = naming_convention_name

    @property
    def ui_naming_convention(self):
        """
        Return a naming convention instance based on the current value set in
        self.naming_convention_name
        :return: naming convention instance
        :rtype: NamingConvention
        """
        return get_convention(self.ui_naming_convention_name)

    @property
    def naming_convention_index(self):
        """
        Return a naming convention index based on the current value set in
        self.naming_convention_name
        :return: index
        :rtype: int
        """
        return get_convention_index(self.ui_naming_convention)