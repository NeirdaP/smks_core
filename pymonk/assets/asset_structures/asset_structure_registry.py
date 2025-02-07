from typing import List, Type

from .asset_structure import AssetStructure
from .biped import Biped
from .facial import Facial
from .quadruped import Quadruped


ASSET_STRUCTURES = [Biped, Quadruped, Facial]
NAME_TO_ASSET_STRUCTURE = {_.get_name(): _ for _ in ASSET_STRUCTURES}


class AssetStructuresRegistry:
    @classmethod
    def names(cls) -> List[str]:
        """
        Returns:
            list of asset structure names
        """
        return list(NAME_TO_ASSET_STRUCTURE.keys())

    @classmethod
    def classes(cls) -> List[Type[AssetStructure]]:
        """
        Returns:
            list of asset structure classes
        """
        return ASSET_STRUCTURES

    @classmethod
    def get_from_name(cls, name: str) -> Type[AssetStructure]:
        """
        Args:
            name: Name of the asset structure

        Returns:
            Structure class Type
        """
        return NAME_TO_ASSET_STRUCTURE[name]

    @classmethod
    def get_from_index(cls, index: int) -> Type[AssetStructure]:
        """
        Args:
            index: asset structure index

        Returns:
            Structure class Type
        """
        return ASSET_STRUCTURES[index]
