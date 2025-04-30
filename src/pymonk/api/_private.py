from pymel import core as pm
from pymel.core.nodetypes import Transform

from smks_core.src.maya.nodes.xforms.enums import MayaXform
from smks_core.src.pymonk.api.controllers.pycoeur_limb_controller import \
    PycoeurLimbController
from smks_core.src.pymonk.api.limb_models import get_root_limb_models
from smks_core.src.pymonk.core.assets.asset import Asset
from smks_core.src.linguistics.english.morphology.plural import plural



def _get_clean_namespace(ns):
    if ns == ':':
        return ''
    if ns and not ns.endswith(':'):
        return f'{ns}:'
    return ns


def _get_root_from_namespace(ns):
    root_limbs = get_root_limb_models(ignore_referenced=False)
    return [_ for _ in root_limbs if _.namespace() == _get_clean_namespace(ns)]


def _get_asset_from_namespace(ns):
    root_limbs = _get_root_from_namespace(ns)
    assert len(root_limbs) == 1, (f'Expected exactly one root_limb from '
                                  f'namespace: {ns}, got: {root_limbs}')
    return Asset(model=root_limbs[0])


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
    selected_transforms = set(pm.ls(sl=True,
                                    type=MayaXform.TRANSFORM.value))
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
