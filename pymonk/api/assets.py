from typing import List

from smks_core.maya.animation.pymel import (reset_items_attrs as
                                            reset_items_attrs_pymel)
from smks_core.maya.nodes.attributes.reset import reset_items_attrs
from smks_core.pymonk.api.limb_models import get_root_limb_models
from smks_core.pymonk.assets.maya.maya_asset import MayaAsset


def get_assets() -> List[MayaAsset]:
    root_limb_models = get_root_limb_models()
    return list(map(MayaAsset, root_limb_models))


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