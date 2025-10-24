# Standard Libraries
from collections import OrderedDict
from typing import Any, List, Dict, Optional, Union

from smks_core.src.smks_utils.linguistics.naming_conventions.sides import (
    SideName, MIRROR_SIDES, get_mirror_side_name)

# Core - Python
from smks_core.src.smks_utils.python.object_types import check_type

# Core - Naming Conventions
from smks_core.src.smks_utils.linguistics.naming_conventions.exceptions import (
    SpecialCoreNameError, EmptyNameError, MultipleSidesError)


class NamingConvention:
    def __init__(self):
        self.verbose = False
        self.default_type_particle = 'item'
        self.type = 'naming_convention'

    # region Properties
    @property
    def name(self):
        return self.class_name()

    @property
    def valid_sides(self) -> List:
        """
        Property that holds an ordered list of valid sides
        Returns:
            ordered list of valid sides
        """
        return list(self.sides.keys())

    @property
    def sides(self) -> OrderedDict:
        """
        Returns:
            OrderedDict of naming convention valid side particle. for side
        """
        raise NotImplementedError('Please Implement.')

    @property
    def types(self) -> Dict:
        """
        Returns:
            mapping dict of item type based name particle
        """
        raise NotImplementedError('Please Implement.')

    @property
    def attributes(self) -> Dict:
        """
        Returns:
            mapping dict of specific rigging attribute based name
        """
        raise NotImplementedError('Please Implement.')

    @property
    def special_core_names(self) -> OrderedDict:
        """
        Returns:
            OrderedDict of defined special core names, ordered by depth
            (first is root).
        """
        raise NotImplementedError('Please Implement.')

    @property
    def sets(self) -> Dict:
        """
        Returns:
            dict of set names for each specific rigging set.
        """
        raise NotImplementedError('Please Implement.')
    # endregion

    # region Class Methods
    @classmethod
    def class_name(cls):
        return cls.__name__
    # endregion

    # region Static Methods
    @staticmethod
    def get_dict_value(label: str, key: str, input_dict: dict,
                       valid: str) -> Any:
        """
        Args:
            label: label associated with the given input_dict
            key: dict key that should exist in given input_dict
            input_dict: dict to get value from
            valid: expected valid keys as a multi line string

        Returns:
            The value associated with the given key from the given input_dict
        """
        return input_dict[key]

    @staticmethod
    def get_printable_elements(elements_label: str, elements: list) -> str:
        """
        Args:
            elements_label:
            elements:

        Returns:
            multi line printable elements
        """
        valid_parts = [f'Valid {elements_label}:', ]
        valid_parts.extend(elements)
        return_value = '\n    - '.join([str(_) for _ in valid_parts])
        return return_value

    @staticmethod
    def get_rules():
        rules = ('Naming Convention Rules:'
                 'object function should always come last as a suffix '
                 '(msh_grp) optional object side should always come first as '
                 'a prefix (l_arm_skin) try to have only 3 name parts '
                 'whenever possible using lowerCamelCase for the central part '
                 '(r_foreArmArmor_anim)',)
        return '\n    - '.join(rules)
    # endregion

    # region Public Methods
    def get_printable_valid_types(self):
        return self.get_printable_elements('Types', list(self.types.keys()))

    def get_printable_valid_type_parts(self):
        return self.get_printable_elements(
            'Type Parts', list(self.types.values()))

    def get_printable_valid_sides(self):
        return self.get_printable_elements('Sides', list(self.sides.keys()))

    def get_printable_valid_side_parts(self):
        return self.get_printable_elements(
            'Side Parts', list(self.sides.values()))

    def get_printable_valid_attributes(self):
        return self.get_printable_elements(
            'Valid Attributes', list(self.attributes.values()))

    def get_printable_valid_attribute_parts(self):
        return self.get_printable_elements(
            'Valid Attribute parts', list(self.attributes.values()))

    def get_printable_valid_sets(self):
        return self.get_printable_elements(
            'Valid Sets', list(self.sets.values()))

    def get_first_controller_name(self):
        raise NotImplementedError('Please implement')

    def get_second_controller_name(self):
        raise NotImplementedError('Please implement')

    def get_third_controller_name(self):
        raise NotImplementedError('Please implement')

    def get_core_controllers(self) -> OrderedDict:
        """
        Returns:
            OrderedDict of main controllers, use CoreElement enum as keys
        """
        raise NotImplementedError('Please implement.')

    def get_name(self, core_name: str, item_type,
                 side: SideName=None, extra_part: str=None) -> str:
        """
        Args:
            core_name:
            item_type:
            side:
            extra_part:

        Returns:
            result name
        """
        raise NotImplementedError('Please Implement.')

    def get_attr_name(self, att_type: str) -> str:
        """
        Args:
            att_type: type of the attribute to get.

        Returns:
            Attribute name from given attribute type
        """
        return self._get_attr_type_particle(att_type)

    def get_set_name(self, set_type) -> str:
        """
        Return set name from given set type
        Args:
            set_type:

        Returns:
            set name
        """
        return self._get_set_type_particle(set_type)

    def get_side_from_name(self, name: str) -> Optional[SideName]:
        """

        Args:
            name: name from which to guess the side from.

        Returns:
            A guessed side name from given name.
        """
        check_type(name, str, 'name')
        if not name:
            raise EmptyNameError(f'Expected a name argument, got: {name}')
        names = name.split('_')
        sides = []
        for n in names:
            sides.extend([key for key, value in list(self.sides.items())
                          if n == value])
        if len(sides) > 1:
            raise MultipleSidesError('More than one side has been found from '
                                     f'name "{name}".')
        return sides[0] if sides else None

    def get_core_name(self, name: str) -> str:
        """
        Args:
            name: full name string.

        Returns:
            core name parts as a string, joined by _
        """
        core_parts = []
        for _ in name.split('_'):
            if _ not in list(self.sides.values()) and _ not in list(
                    self.types.values()):
                core_parts.append(_)

        if not core_parts:
            raise NameError(f"Unable to get anything else than side or type "
                            f"parts from name: '{name}'")
        return '_'.join(core_parts)

    def get_type_part(self, name: str) -> str:
        """

        Args:
            name:

        Returns:
            type part associated with given name
        """
        type_parts = []
        for part in name.split('_'):
            if part not in list(self.sides.values()) and part in list(
                    self.types.values()):
                type_parts.append(part)

        if not type_parts:
            raise NameError(
                f'No valid type part could be found from name \'{name}\'.\n'
                f'{self.verbose * self.get_printable_valid_type_parts()}')

        if len(type_parts) > 1:
            print(f'Expected a single Type Part, got: {type_parts}. Using the '
                  f'last one only')
            type_parts = type_parts[-1:]

        return '_'.join(type_parts)

    def name_is_of_side(self, name: str, side: SideName) -> bool:
        _side = self.get_side_from_name(name)
        return  _side == side

    def get_mirror_name(self, name: str, from_side: SideName):
        """For three sided limbs, allow to get the appropriate mirror guide."""
        name_parts = name.split('_')
        mirror_name_parts = []

        side_particle = self._get_side_particle(from_side)

        count = 0
        for i, part in enumerate(name_parts):
            if from_side in MIRROR_SIDES and part == side_particle:
                count += 1
                if count > 1:
                    raise NameError(f'Found more than 1 side particle in '
                                    f'name: {name}.')
                mirror_side = get_mirror_side_name(from_side)
                if mirror_side is None:
                    raise ValueError(f'No valid mirror side found for: {part}')
                mirror_side_particle = self._get_side_particle(mirror_side)
                mirror_name_parts.append(mirror_side_particle)
            else:
                mirror_name_parts.append(part)
        result = '_'.join(mirror_name_parts)
        return result
    # endregion

    # region Private Methods
    def _get_side_particle(self, side: Optional[SideName]) -> str:
        """

        Args:
            side:

        Returns:
            side text particle
        """
        if side == 'None':
            side = None
        if isinstance(side, str):
            side = side.lower()
        else:
            side = None
        return self.sides[side]

    def _get_special_core_name(self, core_name: Union[str, Any]) -> str:
        """

        Args:
            core_name:

        Returns:
            special_core_name if defined, otherwise core_name
        """
        try:
            return self.special_core_names.get(core_name, core_name)
        except KeyError:
            raise SpecialCoreNameError(f'Special core name: {core_name} is '
                                       f'not valid.')

    def get_item_type_particle(self, item_type) -> str:
        return self.types[item_type.value]

    def _get_attr_type_particle(self, attr_type: str) -> str:
        return self.attributes[attr_type]

    def _get_set_type_particle(self, set_type: str):
        return self.sets[set_type]
    # endregion

    # region Dunders
    def __repr__(self):
        return repr(self.class_name())
    # endregion
