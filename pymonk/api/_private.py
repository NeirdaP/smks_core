from pymel import core as pm
from pymel.core.nodetypes import Transform

from smks_core.maya.nodes import NodeType
from smks_core.pymonk.assets.maya_asset import MayaAsset
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.limbs.maya_limbs.maya_limb_model_manager import (
    MayaLimbModelManager)
from smks_core.python.list_tools import plural
from supa.lib.py_tools.features.pymonk.controller.pycoeur_controller import (
    PycoeurLimbController)


def _get_clean_namespace(ns):
    if ns == ':':
        return ''
    if ns and not ns.endswith(':'):
        return f'{ns}:'
    return ns


def _get_root_from_namespace(ns, root=PymonkEnum.ROOT):
    root_limbs = MayaLimbModelManager.get_limb_models_of_type(
        root, side=None, ignore_referenced=False)
    return [_ for _ in root_limbs if _.namespace() == _get_clean_namespace(ns)]


def _get_asset_from_namespace(ns):
    root_limbs = _get_root_from_namespace(ns)
    assert len(root_limbs) == 1, (f'Expected only one root_limb from namespace'
                                  f': {ns}, got: {root_limbs}')
    return MayaAsset(model=root_limbs[0])


def _get_namespace_from_anim(anim):
    namespaces = anim.split(':')
    return ':'.join(namespaces[:-1])

def _switch_limb_to_ik(anim: Transform):
    limb = _get_limb_from_anim(anim)
    limb_ctrl = PycoeurLimbController(limb)
    limb_ctrl.ik()


def _switch_limb_to_fk(anim: Transform):
    limb = _get_limb_from_anim(anim)
    limb_ctrl = PycoeurLimbController(limb)
    limb_ctrl.fk()


def _get_selected_controllers() -> list:
    """
    Returns: list of all selected transforms as Pymel instances.
    """
    selected_items = set(pm.ls(sl=True))
    selected_transforms = set(pm.ls(sl=True, type=NodeType.TRANSFORM))
    non_transform_nodes = selected_items - selected_transforms
    amount = len(non_transform_nodes)
    assert amount == 0, (f'Expected only controllers selected, got {amount} '
                         f'non_transform_node{plural(amount)}: '
                         f'{non_transform_nodes}.')

    amount = len(selected_transforms)
    assert amount > 0, (f'Expected at least one controller selected, got '
                        f'{amount}.')
    return list(selected_transforms)


def _get_selected_controller() -> Transform:
    """
    Returns: first selected transform as a Pymel instance.
    """
    selected_controllers = _get_selected_controllers()
    amount = len(selected_controllers)
    assert amount, (f'Expected only one selected controller, got {amount}:'
                    f' {selected_controllers}.')
    return selected_controllers[0]


def _get_limb_from_anim(anim):
    ns = _get_namespace_from_anim(anim)
    asset = _get_asset_from_namespace(ns)
    limb, index = asset.get_limb_from_anim(anim)
    return limb
