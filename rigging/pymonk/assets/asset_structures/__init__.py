from six import string_types
from .biped import Biped
from .facial import Facial
from .quadruped import Quadruped
from .test_structure import TestStructure


class AssetStructures():
    _VALID_STRUCTURES = [
        Biped,
        Quadruped,
        Facial,
        # TestStructure,
    ]
    _STRUCTURES = {}
    for structure in _VALID_STRUCTURES:
        _STRUCTURES[structure().name] = structure

    @classmethod
    def names(cls):
        """
        :return: list of asset structure names
        :rtype: list
        """
        return list(cls._STRUCTURES.keys())

    @classmethod
    def classes(cls):
        """
        :return: list of asset structure classes
        :rtype: list
        """
        return cls._VALID_STRUCTURES

    @classmethod
    def get_from_name(cls, structure_name):
        """
        :param structure_name: structure name
        :type structure_name: str
        :return: structure class
        :rtype: AssetStructure
        """
        if not isinstance(structure_name, string_types):
            raise TypeError(
                'Expected a structure name of type {}, got {}.'.format(
                    string_types, type(structure_name)))
        return cls._STRUCTURES.get(structure_name)

    @classmethod
    def get_from_index(cls, structure_index):
        """
        :param structure_index: asset structure index
        :type structure_index: int
        :return: AssetStructure class
        :rtype: AssetStructure
        """
        return cls._VALID_STRUCTURES[structure_index]
