import pymel.core as pm

from smks_core.pymonk.assets.maya_asset import MayaAsset
from smks_core.pymonk.controller.pymonk_controller import PymonkBaseController
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.limbs.maya_limbs.maya_limb_model_manager import (
    MayaLimbModelManager)
from supa.lib.py_tools.features.pymonk.controller.pycoeur_controller import (
    PycoeurAnimController, PycoeurLimbController)

PYMONK_CONTROLLER = PymonkBaseController()


def clean_namespace(ns):
    if ns == ':':
        return ''
    if ns and not ns.endswith(':'):
        return f'{ns}:'
    return ns


def get_root_from_namespace(ns, root=PymonkEnum.ROOT):
    root_limbs = MayaLimbModelManager.get_limb_models_of_type(
        root, side=None, ignore_referenced=False)
    return [_ for _ in root_limbs if _.namespace() == clean_namespace(ns)]


def get_asset_from_namespace(ns):
    root_limbs = get_root_from_namespace(ns)
    assert len(root_limbs) == 1, (f'Expected only one root_limb from namespace'
                                  f': {ns}, got: {root_limbs}')
    return MayaAsset(model=root_limbs[0])


def get_namespace_from_anim(anim):
    namespaces = anim.split(':')
    return ':'.join(namespaces[:-1])


def get_limb_from_anim(anim):
    ns = get_namespace_from_anim(anim)
    asset = get_asset_from_namespace(ns)
    limb, index = asset.get_limb_from_anim(anim)
    return limb



def set_asset_lod_from_namespace(ns: str, level: int):
    """
    Set Level od Detail of an asset, based on given namespace.
    Args:
        ns: namespace
        level: from 0 to 2

    Raises:

    """
    asset = get_asset_from_namespace(ns)
    asset.set_asset_level_of_detail(level)


def select_all_from_namespace(ns):
    asset = get_asset_from_namespace(ns)
    PYMONK_CONTROLLER.select_all_asset_controllers(asset)


def flip_anim_from_namespace(selected_anim_controllers):
    for anim in selected_anim_controllers:
        anim_ctrl = PycoeurAnimController(anim)
        anim_ctrl.flip()


def reset_selected():
    for anim in pm.ls(sl=True, type='transform'):
        anim_ctrl = PycoeurAnimController(anim)
        anim_ctrl.reset()


def switch_limb_to_ik(anim):
    limb = get_limb_from_anim(anim)
    limb_ctrl = PycoeurLimbController(limb)
    limb_ctrl.ik()


def switch_limb_to_fk(anim):
    limb = get_limb_from_anim(anim)
    limb_ctrl = PycoeurLimbController(limb)
    limb_ctrl.fk()
