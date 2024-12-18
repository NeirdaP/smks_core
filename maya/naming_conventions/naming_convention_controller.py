from smks_core.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION_NAME)
from smks_core.maya.naming_conventions.tools import (get_convention,
                                                     get_convention_index)

from smks_core.python.properties import model_property


class NamingConventionController(object):
    """
    A controller class for managing naming conventions in Autodesk Maya.
    This class provides functionality for selecting a naming convention
    and a side (e.g., left or right).

    Attributes:
    - models: The models associated with this controller, provided at
    initialization.

    Properties:
    - models: Returns the models associated with the controller.
    - ui_naming_convention_name: Property to get or set the current naming
    convention's name.
    - ui_side: Property to get or set the selected side
    (e.g., left, right, etc.).
    - ui_naming_convention: Returns the naming convention instance based on the
    current naming convention name.
    - naming_convention_index: Returns the index of the current naming
    convention.

    Methods:
    - set_naming_convention_name(naming_convention_name): Sets a new naming
    convention name.
      - Parameters:
        - naming_convention_name (str): The name of a registered naming
        convention.
      - Raises:
        - TypeError: If the given naming convention name is not a string.

    This class provides a simple interface for managing naming conventions
    and includes utility methods for updating the naming convention name
    and retrieving the corresponding instance and index.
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
        if not isinstance(naming_convention_name, str):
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
