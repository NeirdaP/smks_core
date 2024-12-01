from smks_core.pymonk.maya.maya_limb_model import MayaLimbModel
from smks_core.pymonk.asset import Asset
from smks_core.pymonk.maya.maya_limb_model_manager import MayaLimbModelManager
from smks_core.pymonk.maya.maya_root_limb import MayaRootLimb
from smks_core.python.object_types import check_type


def create_maya_asset(name: str, naming_convention_name: str) -> Asset:
    manager = MayaLimbModelManager()
    root_limb_model = manager.get_limb_model_from_limb_settings(
            build_type='root', asset_name=name,
            naming_convention_name=naming_convention_name)
    root_limb = MayaRootLimb(root_limb_model)
    return Asset(root_limb)


def get_maya_asset_from_root_limb_model(
        root_limb_model: MayaLimbModel) -> Asset:
    check_type(root_limb_model, MayaLimbModel)
    root_limb = MayaRootLimb(root_limb_model)
    return Asset(root_limb)
