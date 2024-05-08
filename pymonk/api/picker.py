from smks_core.pymonk.api._private import (_switch_limb_to_fk,
                                           _get_selected_controllers,
                                           _get_selected_controller,
                                           _get_asset_from_namespace,
                                           _switch_limb_to_ik)
from smks_core.pymonk.controller.pymonk_controller import PymonkBaseController
from supa.lib.py_tools.features.pymonk.controller.pycoeur_controller import (
    PycoeurAnimController)

PYMONK_CONTROLLER = PymonkBaseController()


def set_asset_lod_from_namespace(ns: str, level: int):
    """
    Set Level od Detail of an asset, based on given namespace.
    Args:
        ns: namespace
        level: from 0 to 2

    Raises:

    """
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
