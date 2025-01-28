from abc import abstractmethod
from collections import OrderedDict
from typing import Any, List, Dict, Optional, Union

from smks_core.maya.naming_conventions.enums import CoreElement
from smks_core.maya.naming_conventions.naming_exceptions import (
    SpecialCoreNameError, ItemTypeError, AttributeTypeError, SetTypeError,
    EmptyNameError, MultipleSidesError)
from smks_core.maya.naming_conventions.sides import (get_mirror_side_name,
                                                     SideName, MIRROR_SIDES)
from smks_core.maya.nodes.shapes.enums import MayaShapeType
from smks_core.maya.nodes.types.enums import (MayaDgType, RigDagType,
                                              RigDgType)
from smks_core.maya.nodes.xforms.enums import MayaXform
from smks_core.python.object_types import check_type


class NamingConvention(object):

    class CoreElement:
        """
        Enum listing core elements (especially for special_core_names property)
        """
        RIG_ROOT = 'rig_root'
        ASSET = 'asset'
        FIRST_CTRL = 'first_controller'
        SECOND_CTRL = 'second_controller'
        THIRD_CTRL = 'third_controller'

    def __repr__(self):
        return repr(self.__class__.__name__)

    def __init__(self):
        super().__init__()
        self.verbose = False
        self.default_type_particle = 'item'
        self.type = 'naming_convention'

    @property
    def name(self) -> str:
        return self.__class__.__name__

    @property
    def valid_sides(self) -> List:
        """
        Property that holds an ordered list of valid sides
        :return: ordered list of valid sides
        :rtype: list
        """
        return list(self.sides.keys())

    @property
    @abstractmethod
    def sides(self) -> OrderedDict:
        """
        Returns:
            OrderedDict of naming convention valid side particle. for side
        """
        ...

    @property
    @abstractmethod
    def types(self) -> Dict:
        """
        Returns:
            mapping dict of item type based name particle
        """
        ...

    @property
    @abstractmethod
    def attributes(self) -> Dict:
        """
        Returns:
            mapping dict of specific rigging attribute based name
        """
        ...

    @property
    @abstractmethod
    def special_core_names(self) -> OrderedDict:
        """
        Returns:
            OrderedDict of defined special core names, ordered by depth
            (first is root).
        """
        ...

    @property
    @abstractmethod
    def sets(self) -> Dict:
        """
        Returns:
            dict of set names for each specific rigging set.
        """
        ...

    def get_dict_value(self, label: str, key: str, input_dict: dict,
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
        # if key not in input_dict.keys():
        #     raise KeyError(f'No definition of {label} \'{key}\' in '
        #                    f'{self.name} naming convention.\n{valid}.')
        return input_dict[key]

    @staticmethod
    def get_printable_elements(elements_label: str, elements: list) -> str:
        """

        :param elements_label:
        :type elements_label:
        :param elements:
        :type elements:
        :return: multi line printable elements
        :rtype: str
        """
        valid_parts = [f'Valid {elements_label}:', ]
        valid_parts.extend(elements)
        return_value = '\n    - '.join([str(_) for _ in valid_parts])
        return return_value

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

    @staticmethod
    def get_rules():
        rules = (
            'Naming Convention Rules:'
            'object function should always come last as a suffix (msh_grp)',
            'optional object side should always come first as a prefix '
            '(l_arm_skin)',
            'try to have only 3 name parts whenever possible using '
            'lowerCamelCase for the central part (r_foreArmArmor_anim)',
        )
        return '\n    - '.join(rules)

    def get_root_name(self):
        core_name = self.special_core_names.get(CoreElement.RIG_ROOT)
        return self.get_name(core_name=core_name, item_type='controller',
                             side=None, extra_part='')

    def get_first_controller_name(self):
        core_name = self.special_core_names.get(CoreElement.FIRST_CTRL)
        return core_name


    def get_second_controller_name(self):
        core_name = self.special_core_names.get(CoreElement.SECOND_CTRL)
        return core_name

    def get_third_controller_name(self):
        core_name = self.special_core_names.get(CoreElement.THIRD_CTRL)
        return core_name

    def get_core_controllers(self) -> OrderedDict:
        """
        Returns:
            OrderedDict of main controllers, use CoreElement enum as keys
        """
        controllers = OrderedDict()
        for key, value in list(self.special_core_names.items()):
            controllers[key] = self.get_name(core_name=value,
                                             item_type=RigDagType.CONTROLLER,
                                             side='center', extra_part='')
        return controllers

    def get_side_particle(self, side: Optional[SideName]) -> str:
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
        # return self.get_dict_value('side', side, self.sides,
        #                            self.get_printable_valid_sides())
        return self.sides[side]

    def get_special_core_name(self, core_name: Union[str, CoreElement]) -> str:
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

    def get_item_type_particle(
            self, item_type: Union[MayaXform, MayaShapeType, MayaDgType,
            RigDagType, RigDgType]) -> str:
        # try:
        #     return self.get_dict_value('item_type', item_type, self.types,
        #                                self.get_printable_valid_types())
        # except KeyError:
        #     raise ItemTypeError(f'Item type: {item_type} is not valid.')
        check_type(item_type, (MayaXform, MayaShapeType, MayaDgType,
                               RigDagType, RigDgType))
        return self.types[item_type.value]

    def get_attr_type_particle(self, attr_type: str) -> str:
        # try:
        #     return self.get_dict_value(
        #         'attribute_type', attr_type, self.attributes,
        #         self.get_printable_valid_attributes())
        # except KeyError:
        #     raise AttributeTypeError(f'Attribute type: {attr_type} is not '
        #                              f'valid.')
        return self.attributes[attr_type]

    def get_set_type_particle(self, set_type: str):
        # try:
        #     return self.get_dict_value('set_type', set_type, self.sets,
        #                                self.get_printable_valid_sets())
        # except KeyError:
        #     raise SetTypeError(f'Set Type: {set_type} is not valid.')
        return self.sets[set_type]

    @abstractmethod
    def get_name(self, core_name: str,
                 item_type: Union[MayaDgType, RigDagType, MayaShapeType],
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
        core_name = self.get_special_core_name(core_name)
        side_particle = self.get_side_particle(side)
        type_particle = self.get_item_type_particle(item_type)
        try:
            side = self.get_side_from_name(core_name)
        except EmptyNameError:
            side = 'center'
        side_prefix = f'{side}_'
        if core_name.startswith(side_prefix):
            core_name = core_name.replace(side_prefix, '')
        name_parts = [_f for _f
                      in (side_particle, core_name, extra_part, type_particle)
                      if _f]
        return '_'.join(name_parts)

    def get_attr_name(self, att_type: str) -> str:
        """
        Args:
            att_type: type of the attribute to get.

        Returns:
            Attribute name from given attribute type
        """
        return self.get_attr_type_particle(att_type)

    def get_set_name(self, set_type) -> str:
        """
        Return set name from given set type
        Args:
            set_type:

        Returns:
            set name
        """
        return self.get_set_type_particle(set_type)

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

    def get_rf_attributes(self):
        return [self.attributes.get(_) for _ in self.attributes
                if _.startswith('rf_')]

    def name_is_of_side(self, name: str, side: SideName) -> bool:
        _side = self.get_side_from_name(name)
        return  _side == side

    def get_names_of_side(self, names: List[str], side: SideName) -> List[str]:
        names_of_side = []
        for name in names:
            if self.name_is_of_side(name, side):
                names_of_side.append(name)
        return names_of_side

    def get_mirror_name(self, name: str, from_side: SideName):
        """For three sided limbs, allow to get the appropriate mirror guide."""
        name_parts = name.split('_')
        mirror_name_parts = []

        side_particle = self.get_side_particle(from_side)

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
                mirror_side_particle = self.get_side_particle(mirror_side)
                mirror_name_parts.append(mirror_side_particle)
            else:
                mirror_name_parts.append(part)
        result = '_'.join(mirror_name_parts)
        return result
