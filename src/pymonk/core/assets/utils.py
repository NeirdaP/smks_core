from smks_core.src.maya.animation.pymel import reset_items_attrs
from smks_core.src.maya.selection.pymel import select_items
from smks_core.src.pymonk.core.assets.asset import Asset
from smks_core.src.python.object_types import check_type


def select_all_asset_controllers(asset: Asset):
    check_type(asset, Asset, 'asset')
    all_asset_controllers = asset.recursive_child_anims
    select_items(all_asset_controllers)


def reset_all(asset: Asset):
    """Reset all asset's controllers"""
    check_type(asset, Asset, 'asset')
    all_asset_controllers = asset.recursive_child_anims
    reset_items_attrs(all_asset_controllers)
