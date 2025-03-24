from smks_core.src.pymonk.core.asset_structures.asset_structure import (
    AssetStructure)
from smks_core.src.pymonk.core.asset_structures.asset_structure_registry import (
    AssetStructuresRegistry)


def get_asset_structure_names():
    return AssetStructuresRegistry.names()

def get_asset_structure_from_name(name: str) -> AssetStructure:
    class_type = AssetStructuresRegistry.get_from_name(name)
    return class_type()
