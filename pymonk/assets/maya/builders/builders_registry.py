from enum import Enum
from typing import Tuple, Type, Dict, List, Union

from smks_core.pymonk.assets.maya.builders.tools import check_builder_name


class Category(Enum):
    GUIDE = 'guide'
    MOD = 'mod'
    RIG = 'rig'


class BuildersRegistry(object):
    """
    Class that holds dicts for each builder groups (either, guide, mod or rig
    builder), allowing to get any builder class from its string name
    representation.
    """

    def __init__(self):
        super().__init__()
        self._category_builders = dict()
        for category in Category:
            self._category_builders[category] = {}

    @property
    def category_builders(self) -> Dict[Category, Dict[str, Type]]:
        """
        Returns the dictionary of categories, each containing a dictionary of
        builder classes.
        """
        return self._category_builders

    @property
    def builders(self) -> Dict[str, Type]:
        """
        Returns a combined dictionary of all builders from all categories.
        """
        return {name: cls for category in self._category_builders.values()
                for name, cls in category.items()}

    def register_builder(self, builder_class: Type, category: Category):
        """
        Registers a builder class under the specified category.

        Args:
            builder_class (Type): The builder class to register.
            category (Category): The category under which to register the builder.

        Raises:
            ValueError: If the category is not valid.
        """
        if not isinstance(category, Category):
            raise ValueError(f'Invalid category: {category}. Expected a '
                             f'Category enum value.')
        builder_name = builder_class.__name__
        if builder_name in self._category_builders[category]:
            raise ValueError(f'Builder \'{builder_name}\' is already '
                             f'registered in the \'{category.name}\' '
                             f'category.')

        self._category_builders[category][builder_name] = builder_class

    def get_builder(self, builder_name: str) -> Type:
        """
        Retrieves a builder class by name.

        Args:
            builder_name (str): The name of the builder class to retrieve.

        Returns:
            Type: The builder class found.

        Raises:
            LookupError: If the builder is not found.
        """
        check_builder_name(builder_name)
        builder = self.builders.get(builder_name)
        if not builder:
            available_builders = ", ".join(self.builders.keys())
            raise LookupError(f'Builder \'{builder_name}\' not found in any '
                              f'category. Available builders: '
                              f'{available_builders}')
        return builder

    def get_builders(
            self, builder_names: Union[Tuple[str], List[str]]) -> List[Type]:
        """
        Retrieves multiple builder classes by their names, ensuring they meet
        naming conventions and exist.

        Args:
            builder_names: The names of the builders to
            retrieve.

        Returns:
            List of builder classes.
        """
        return [self.get_builder(_) for _ in builder_names]
