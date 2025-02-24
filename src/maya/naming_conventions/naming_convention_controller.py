from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION_NAME)
from smks_core.src.maya.naming_conventions.enums import NamingConventionName
from smks_core.src.maya.naming_conventions.utils import (get_convention,
                                                         get_convention_index)
from smks_core.src.python.object_types import check_type

from smks_core.src.python.properties import model_property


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

    def set_naming_convention_name(self, naming_convention_name: str):
        """
        Set a new naming_convention name, from which naming_convention (
        instance) and naming_convention_index (int) properties will
        automatically be updated
        Args:
            naming_convention_name: Name of a registered naming convention

        Raises:
            TypeError: if given naming_convention_name is not a str instance.

        """
        check_type(naming_convention_name, str)
        self.ui_naming_convention_name = naming_convention_name

    @property
    def ui_naming_convention(self):
        """
        Returns:
            Naming convention instance based on the current value set in
            self.naming_convention_name.
        """
        name = self.ui_naming_convention_name
        if isinstance(name, NamingConventionName):
            name = name.value
        return get_convention(name)

    @property
    def naming_convention_index(self):
        """
        Returns:
            Naming convention index based on the current value set in
            self.naming_convention_name.
        """
        return get_convention_index(self.ui_naming_convention)
