from typing import Tuple, Type, Dict, List, Union, Set

from smks_core.logging import LOGGER
from smks_core.pymonk.builder import Builder
from smks_core.pymonk.exceptions.builders import UnregisteredBuilderError
from smks_core.pymonk.maya.builders.enums import Category


class BuildersRegistry(object):
    """
    Class that holds dicts for each builder groups (either, guide, mod or rig
    builder), allowing to get any builder class from its string name
    representation.
    """
    @staticmethod
    def check_builder_name(builder_name: str):
        """
        Check that a builder name adheres to naming conventions (ends with
        'Builder').

        Args:
            builder_name (str): The builder name to validate.

        Raises:
            TypeError: If the builder_name is not of type str.
            ValueError: If the name does not end with 'Builder'.
        """
        if not isinstance(builder_name, str):
            raise TypeError(f'Expected a builder_name of type str, got: '
                            f'{builder_name} (type: {type(builder_name)}).')
        if not builder_name.endswith('Builder'):
            raise NameError(
                    f'Expected a builder name ending with \'Builder\', '
                    f'got: {builder_name}.')

    def __init__(self):
        super().__init__()
        self._category_builders = dict()
        for category in Category:
            self._category_builders[category] = {}

    @property
    def category_builders(self) -> Dict[Category, Dict[str, Type[Builder]]]:
        """
        Returns the dictionary of categories, each containing a dictionary of
        builder classes.
        """
        return self._category_builders

    @property
    def builders(self) -> Dict[str, Type[Builder]]:
        """
        Returns a combined dictionary of all builders from all categories.
        """
        return {name: cls for category in self._category_builders.values()
                for name, cls in category.items()}

    def register_builder(self, category: Category, builder_class: Type):
        """
        Registers a builder class under the specified category.

        Args:
            builder_class (Type): The builder class to register.
            category (Category): The category under which to register the
            builder.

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

    def register_builders(self, category: Category,
                          builder_classes: Set[Type]) -> int:
        if not builder_classes:
            raise ValueError(f'Expected builders, got: {builder_classes}')
        count = 0
        for builder_class in builder_classes:
            self.register_builder(category, builder_class)
            count += 1
        return count

    def get_category_builder(self, category: Category,
                             builder_name: str) -> Type[Builder]:
        """
        Retrieves a builder class by name.

        Args:
            category:
            builder_name (str): The name of the builder class to retrieve.

        Returns:
            Type: The builder class found.

        Raises:
            LookupError: If the builder is not found.
        """
        LOGGER.info(f'category: {category}')
        LOGGER.info(f'builder_name: {builder_name}')
        self.check_builder_name(builder_name)
        try:
            builder_type = self.category_builders[category][builder_name]
        except KeyError as e:
            raise UnregisteredBuilderError(f'Unable to find a '
                                           f'{category.value} builder named: '
                                           f'{builder_name}.')
        LOGGER.info(f'builder_type: {builder_type}')
        return builder_type

    def get_category_builders(
        self, category: Category,
        builder_names: Union[Tuple[str], List[str]]) -> List[Type[Builder]]:
        """
        Retrieves multiple builder classes by their names, ensuring they meet
        naming conventions and exist.

        Args:
            category:
            builder_names: The names of the builders to
            retrieve.

        Returns:
            List of builder classes.
        """
        return [self.get_category_builder(category, _) for _ in builder_names]

    def get_builder(self, builder_name: str) -> Type[Builder]:
        """
        Retrieves a builder class by name.

        Args:
            builder_name (str): The name of the builder class to retrieve.

        Returns:
            Type: The builder class found.

        Raises:
            LookupError: If the builder is not found.
        """
        self.check_builder_name(builder_name)
        builder = self.builders.get(builder_name)
        if not builder:
            available_builders = ", ".join(self.builders.keys())
            raise LookupError(f'Builder \'{builder_name}\' not found in any '
                              f'category. Available builders: '
                              f'{available_builders}')
        return builder

    def get_guide_builders(self, builder_names: List[str]):
        return self.get_category_builders(Category.GUIDE, builder_names)

    def get_mod_builders(self, builder_names: List[str]):
        return self.get_category_builders(Category.MOD, builder_names)

    def get_rig_builders(self, builder_names: List[str]):
        return self.get_category_builders(Category.RIG, builder_names)

    def get_post_rig_builders(self, builder_names: List[str]):
        return self.get_category_builders(Category.POST_RIG, builder_names)

    def get_builders(
        self,
        builder_names: Union[Tuple[str], List[str]]) -> List[Type[Builder]]:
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
