from typing import List

from smks_core.src.maya.animation.pymel import (reset_items_attrs as
                                            reset_items_attrs_pymel)
from smks_core.src.maya.nodes.attributes.reset import reset_items_attrs
from smks_core.src.pymonk.api.limb_models import get_root_limb_models
from smks_core.src.pymonk.core.assets.asset import Asset


def get_assets() -> List[Asset]:
    root_limb_models = get_root_limb_models()
    return list(map(Asset, root_limb_models))


def reset_asset_controllers_pymel(asset):
    anims = asset.recursive_child_anims
    reset_items_attrs_pymel(anims)


def reset_asset_controllers(asset):
    anims = [_.name() for _ in asset.recursive_child_anims]
    reset_items_attrs(anims)


def reset_all_assets_controllers():
    for asset in get_assets():
        reset_asset_controllers_pymel(asset)


def reset_all_assets_controllers_cmds():
    for asset in get_assets():
        reset_asset_controllers(asset)