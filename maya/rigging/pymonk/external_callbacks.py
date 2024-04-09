from smks_core.maya.rigging.pymonk.limbs.maya_limbs.maya_limb_model_manager import (
    MayaLimbModelManager)
from smks_core.maya.rigging.pymonk.assets.maya_asset import MayaAsset
from smks_core.maya.rigging.pymonk.settings.pymonk_enum import PymonkEnum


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


def set_asset_lod_from_namespace(ns, level):
    asset = get_asset_from_namespace(ns)
    asset.set_asset_level_of_detail(level)
