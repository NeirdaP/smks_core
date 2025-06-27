from typing import Optional, Tuple

from maya import cmds

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.rigging.enums import RigDagType
from smks_core.src.maya.naming_conventions.utils import get_convention

from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import LimbAttribute
from smks_core.src.pymonk.core.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)


def get_unique_label(limb_label, increment: int) -> str:
    increment = str(increment) if increment else ''
    return f'{limb_label}{increment}'


def update_limb_model_name(
        limb_model: MayaLimbModel) -> Optional[Tuple[str, MayaLimbModel]]:
    """
    Compute name based on increment attribute's value and sets self's
    name if any different.
    Returns:
        New name if renamed, else None
    """
    limb_model = f'{limb_model}'
    naming_convention_name = cmds.getAttr(
            f'{limb_model}.{LimbAttribute.NAMING_CONVENTION_NAME}')

    limb_label = cmds.getAttr(f'{limb_model}.{LimbAttribute.OTHER_TYPE}')
    increment = cmds.getAttr(f'{limb_model}.{LimbAttribute.INCREMENT}')
    unique_label = get_unique_label(limb_label=limb_label, increment=increment)

    side = cmds.getAttr(f'{limb_model}.{LimbAttribute.SIDE}', asString=True)
    LOGGER.info(f'side: {side}')

    naming_convention = get_convention(naming_convention_name)

    new_name = naming_convention.get_name(core_name=unique_label,
            item_type=RigDagType.LIMB, side=side, extra_part='')
    LOGGER.info(f'new_name: {new_name}')
    old_name = limb_model
    if old_name != new_name:
        # result = self.model.rename(new_name)
        cmds.lockNode(limb_model, lock=False)
        LOGGER.info(f'Renaming {limb_model} into: {new_name}')
        result = cmds.rename(limb_model, new_name)
        cmds.lockNode(result, lock=True)
        return old_name, result
    return None
