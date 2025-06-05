from smks_core.src.pymonk.api._private import (_switch_limb_to_fk,
                                               _get_selected_controllers,
                                               _get_selected_controller,
                                               _get_asset_from_namespace,
                                               _switch_limb_to_ik,
                                               _get_namespace_from_selection)
from smks_core.src.pymonk.api.controllers.pycoeur_anim_controller import (
    PycoeurAnimController)
from smks_core.src.pymonk.api.facades.assets_facade import AssetsFacade
from smks_core.src.pymonk.core.assets.asset import Asset

PYMONK_CONTROLLER = AssetsFacade()


def set_asset_lod_from_namespace(level: int, asset: Asset=None, ns: str=None):
    """
    Set Level od Detail of an asset, based on given namespace.
    Args:
        level: from 0 to 2
        asset:
        ns: namespace

    Raises:

    """
    if asset is None:
        if ns is None:
            ns = _get_namespace_from_selection()
        asset = _get_asset_from_namespace(ns)
    asset.set_asset_level_of_detail(level)


def select_all_animation_controllers_from_namespace(ns):
    asset = _get_asset_from_namespace(ns)
    PYMONK_CONTROLLER.select_all_asset_controllers(asset)


def flip_anim_from_namespace(selected_anim_controllers):
    for anim in selected_anim_controllers:
        anim_ctrl = PycoeurAnimController(anim)
        anim_ctrl.flip()


def reset_selected_animation_controllers():
    for anim in _get_selected_controllers():
        anim_ctrl = PycoeurAnimController(anim)
        anim_ctrl.reset()


def switch_limb_to_fk_from_selected():
    """
    - Identify limb from selected animation controller (finger > arm,
    toe > leg).
    - Snap the entire Fk controllers of the Limb to match the Ik controller's
    pose.
    - Set a Keyframe to Switch kinematics mode from Ik -> to Fk.
    """
    anim_controller = _get_selected_controller()
    _switch_limb_to_fk(anim_controller)


def switch_limb_to_ik_from_selected():
    """
    - Identify limb from selected animation controller (finger > arm,
    toe > leg).
    - Snap the entire Ik controllers of the Limb to match the Fk controller's
    pose.
    - Set a Keyframe to Switch kinematics mode from Fk -> to Ik.
    """
    anim_controller = _get_selected_controller()
    _switch_limb_to_ik(anim_controller)
