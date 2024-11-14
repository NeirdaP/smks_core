from smks_core.pymonk.assets.asset_structures.asset_structure_registry import (
    AssetStructuresRegistry)


def get_asset_structure_names():
    return AssetStructuresRegistry.names()

def get_asset_structure_from_name(name: str):
    return AssetStructuresRegistry.get_from_name(name)
